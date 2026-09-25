.text
.globl _map_filter_u64
.p2align 2
/* Intentional fault: write one past out capacity (out[n]) then return 0. */
_map_filter_u64:
    cbz x1, 1f
    /* Store at out[n] — beyond a capacity-n buffer. */
    str xzr, [x2, x1, lsl #3]
1:
    mov x0, #0
    ret
