#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <errno.h>     // for EINTR
#include <fcntl.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <time.h>
#include <sys/stat.h>
#include <pthread.h>
#include <stdbool.h>
#include <string.h>

int numThreads = 0;
uint8_t *buffer = NULL;
uint64_t chunkSize = 0;
// Print out the usage of the program and exit.
void usage(char*);
uint32_t jenkins_one_at_a_time_hash(const uint8_t* , uint64_t );
void *child(void *ptr);

// Child function implementation
void *child(void *ptr) {
  uint32_t n = *(uint32_t *)ptr;
  uint32_t left = 2*n + 1;
  uint32_t right = 2*n + 2;
  bool child1 = (left < (uint32_t)numThreads);
  bool child2 = (right < (uint32_t)numThreads);
  pthread_t thread1;
  pthread_t thread2;
  int status;
  if (child1) {
       status = pthread_create(&thread1, NULL, child, &left);

       if (status != 0) {
                fprintf(stderr, "pthread_create: %s\n", strerror(status));
                exit(EXIT_FAILURE);
       }
  }
  if (child2) {
       status = pthread_create(&thread2, NULL, child, &right);

        if (status != 0) {
                fprintf(stderr, "pthread_create: %s\n", strerror(status));
                exit(EXIT_FAILURE);
        }
  }
  uint32_t hash = jenkins_one_at_a_time_hash(&buffer[n * chunkSize], chunkSize);
  void *ptr1 = NULL;
  void *ptr2 = NULL;
  if (child1) {
       status = pthread_join(thread1, &ptr1);

       if (status != 0) {
                fprintf(stderr, "pthread_join: %s\n", strerror(status));
                exit(EXIT_FAILURE);
       }
  }
  if (child2) {
       status = pthread_join(thread2, &ptr2);

       if (status != 0) {
                fprintf(stderr, "pthread_join: %s\n", strerror(status));
                exit(EXIT_FAILURE);
       }
  }
  uint32_t hashChild1 = 0;
  uint32_t hashChild2 = 0;
  if (child1) {
       hashChild1 = *(uint32_t *)ptr1;
       free(ptr1);
  }
  if (child2) {
       hashChild2 = *(uint32_t *)ptr2;
       free(ptr2);
  }
  char results[100];

  if (child1 && child2) {
       sprintf(results, "%u%u%u", hash, hashChild1, hashChild2);
  }
  else if (child1) {
       sprintf(results, "%u%u", hash, hashChild1);
  }
  if (child1) {
       hash = jenkins_one_at_a_time_hash((const uint8_t *)results, (uint64_t)strlen(results));
  }
  uint32_t *result = malloc(sizeof(uint32_t));
  if (result == NULL) {
       perror("Memory allocation failure");
       exit(EXIT_FAILURE);
  }
  *result = hash;
  pthread_exit(result);
}

int main(int argc, char *argv[])
{
  int32_t fd;
  // input checking
  if (argc != 3)
    usage(argv[0]);

  numThreads = atoi(argv[2]);
  if (numThreads <= 0) {
        usage(argv[0]);
  }
  // open input file
  fd = open(argv[1], O_RDONLY);
  if (fd == -1) {
    perror("open failed");
    exit(EXIT_FAILURE);
  }

  // use fstat to get file size
  struct stat fileInfo;
  if (fstat(fd, &fileInfo)) {
                perror("file not found.");
                exit(EXIT_FAILURE);
        }
  uint64_t fileSize = fileInfo.st_size;
  chunkSize = fileSize / numThreads;
  buffer = malloc(fileSize);
  if (buffer == NULL) {
                perror("Memory allocation failure.");
                exit(EXIT_FAILURE);
  }
  uint64_t nread = 0;
  ssize_t n = 0;
  //as long as there is more data to read, keep reading! We may need to use multiple read() to read huge files.
  while ((nread < fileSize) && ((n = read(fd, &buffer[nread], fileSize-nread)) > 0)) {
        nread += n;
        //n = read(fd, &buffer[nread], fileSize-nread);
  }

  if (n < 0) {
                perror("File read error.");
                exit(EXIT_FAILURE);
        }

  struct timespec start, end;
  clock_gettime(CLOCK_MONOTONIC, &start);

  pthread_t root;
  uint32_t rootIndex = 0;
  void *rootResult = NULL;
  int status;
  status = pthread_create(&root, NULL, child, (void *)&rootIndex);

  if (status != 0) {
        fprintf(stderr, "pthread_create: %s\n", strerror(status));
        exit(EXIT_FAILURE);
  }
  status = pthread_join(root, &rootResult);

  if (status != 0) {
        fprintf(stderr, "pthread_join: %s\n", strerror(status));
        exit(EXIT_FAILURE);
  }

  // Retrieve the final hash from the root thread
  uint32_t hash = *(uint32_t *)rootResult;
  free(rootResult);

  clock_gettime(CLOCK_MONOTONIC, &end);
  double elapsed = (end.tv_sec - start.tv_sec) + (end.tv_nsec - start.tv_nsec) / 1e9;
  printf("hash value = %u \n", hash);
  printf("time taken = %f \n", elapsed);
  free(buffer);
  close(fd);
  return EXIT_SUCCESS;
}


uint32_t jenkins_one_at_a_time_hash(const uint8_t* key, uint64_t length)
{
  uint64_t i = 0;
  uint32_t hash = 0;

  while (i != length) {
    hash += key[i++];
    hash += hash << 10;
    hash ^= hash >> 6;
  }
  hash += hash << 3;
  hash ^= hash >> 11;
  hash += hash << 15;
  return hash;
}


void usage(char* s)
{
  fprintf(stderr, "Usage: %s filename num_threads\n", s);
  exit(EXIT_FAILURE);
}
