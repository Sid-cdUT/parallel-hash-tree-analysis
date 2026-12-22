#!/bin/bash

set -euo pipefail

output="net02_extended_$(date +%Y%m%d_%H%M%S).csv"
reference="combined_results.csv"

echo "file,size_bytes,threads,trial,hash,time_seconds" > "$output"

for file in tc2 tc3 tc4; do

        size=$(stat -Lc%s "../$file")

        for threads in 1 2 4 16 32 64 128; do

                first_hash=""
                expected_hash=$(awk -F, -v f="$file" -v t="$threads" \
                        '$1==f && $3==t {print $5; exit}' "$reference")

                for trial in 1 2 3 4 5; do

                        result=$(../htree_bench "../$file" "$threads")

                        hash=$(echo "$result" | awk '/hash value/ {print $4}')
                        elapsed=$(echo "$result" | awk '/time taken/ {print $4}')

                        if [[ ! "$hash" =~ ^[0-9]+$ ]] ||
                        [[ ! "$elapsed" =~ ^[0-9]+\.[0-9]+$ ]]; then
                        echo "Invalid benchmark output"
                        exit 1
                        fi

                        if [[ -z "$first_hash" ]]; then
                        first_hash="$hash"
                        elif [[ "$hash" != "$first_hash" ]]; then
                        echo "Inconsistent hash detected"
                        exit 1
                        fi

                        if [[ -n "$expected_hash" && "$hash" != "$expected_hash" ]]; then
                                echo "Cross-server hash mismatch: $file $threads"
                                exit 1
                        fi

                        echo "$file,$size,$threads,$trial,$hash,$elapsed" >> "$output"

                        echo "$file | Threads: $threads | Trial: $trial | Time: $elapsed"
                done
        done
done

echo "Benchmark complete: $output"
