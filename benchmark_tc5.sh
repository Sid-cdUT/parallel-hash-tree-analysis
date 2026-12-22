#!/bin/bash

set -euo pipefail

files=(tc5)
threads=(1 4 16 32 64)
trials=5

output="tc5_results_$(date +%Y%m%d_%H%M%S).csv"
echo "file,size_bytes,threads,trial,hash,time_seconds" > "$output"

for file in "${files[@]}"; do

        size=$(stat -Lc '%s' "../$file")

        for thread in "${threads[@]}"; do

                expected=$(awk -v n="$thread" '/num Threads/ {t=$4} /hash value/ && t==n {print $4; exit} ' "../hash_$file")
                first_hash=""

                for ((trial=1; trial<=trials; trial++)); do

                        result=$(../htree_bench "../$file" "$thread")

                        hash=$(echo "$result" | awk '/hash value/ {print $4}')

                        elapsed=$(echo "$result" | awk '/time taken/ {print $4}')

                        if [[ ! "$hash" =~ ^[0-9]+$ || ! "$elapsed" =~ ^[0-9]+\.[0-9]+$ ]]; then
                                echo "Invalid result: $file $thread $trial" >&2
                                exit 1
                        fi

                        if [[ -n "$expected" && "$hash" != "$expected" ]]; then
                                echo "Warning: Reference hash mismatch: $file $thread" >&2
                        fi

                        if [[ "$trial" -eq 1 ]]; then
                                first_hash="$hash"
                        elif [[ "$hash" != "$first_hash" ]]; then
                                echo "Inconsistent hash: $file $thread" >&2
                                exit 1
                        fi

                        echo "$file,$size,$thread,$trial,$hash,$elapsed" >> "$output"

                        echo "Completed: $file $thread threads Trial $trial"
                done
        done
done
