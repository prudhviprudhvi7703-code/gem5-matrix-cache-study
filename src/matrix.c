#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int parse_positive_int(const char *text, const char *name)
{
    char *end = NULL;
    errno = 0;
    long value = strtol(text, &end, 10);
    if (errno != 0 || end == text || *end != '\0' || value <= 0 || value > 4096) {
        fprintf(stderr, "invalid %s: %s\n", name, text);
        exit(EXIT_FAILURE);
    }
    return (int)value;
}

int main(int argc, char **argv)
{
    if (argc != 3) {
        fprintf(stderr, "usage: %s MATRIX_SIZE TILE_SIZE\n", argv[0]);
        return EXIT_FAILURE;
    }

    const int n = parse_positive_int(argv[1], "matrix size");
    const int tile = parse_positive_int(argv[2], "tile size");
    const size_t elements = (size_t)n * (size_t)n;

    double *a = malloc(elements * sizeof(*a));
    double *b = malloc(elements * sizeof(*b));
    double *c = calloc(elements, sizeof(*c));
    if (a == NULL || b == NULL || c == NULL) {
        fprintf(stderr, "allocation failed for %d x %d matrices\n", n, n);
        free(a);
        free(b);
        free(c);
        return EXIT_FAILURE;
    }

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            a[(size_t)i * n + j] = (double)((i + 3 * j) % 7 - 3);
            b[(size_t)i * n + j] = (double)((3 * i + j) % 5 - 2);
        }
    }

    for (int ii = 0; ii < n; ii += tile) {
        const int i_end = ii + tile < n ? ii + tile : n;
        for (int kk = 0; kk < n; kk += tile) {
            const int k_end = kk + tile < n ? kk + tile : n;
            for (int jj = 0; jj < n; jj += tile) {
                const int j_end = jj + tile < n ? jj + tile : n;
                for (int i = ii; i < i_end; ++i) {
                    for (int k = kk; k < k_end; ++k) {
                        const double aik = a[(size_t)i * n + k];
                        for (int j = jj; j < j_end; ++j) {
                            c[(size_t)i * n + j] += aik * b[(size_t)k * n + j];
                        }
                    }
                }
            }
        }
    }

    double checksum = 0.0;
    for (size_t index = 0; index < elements; ++index) {
        checksum += c[index];
    }
    printf("matrix_n=%d tile=%d checksum=%.0f\n", n, tile, checksum);

    free(a);
    free(b);
    free(c);
    return EXIT_SUCCESS;
}
