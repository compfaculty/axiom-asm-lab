.text
.globl _sum_array
.p2align 2
/* Deliberate hang fixture for native runner timeout tests (T015). */
_sum_array:
1:
    b 1b
