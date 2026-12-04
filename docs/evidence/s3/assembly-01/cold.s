	.file	"cold.c"
	.intel_syntax noprefix
 # GNU C11 (MinGW-W64 x86_64-ucrt-posix-seh, built by Brecht Sanders, r2) version 14.2.0 (x86_64-w64-mingw32)
 #	compiled by GNU C version 14.2.0, GMP version 6.3.0, MPFR version 4.2.1, MPC version 1.3.1, isl version isl-0.27-GMP

 # GGC heuristics: --param ggc-min-expand=100 --param ggc-min-heapsize=131072
 # options passed: -masm=intel -mtune=generic -march=x86-64 -g -O2 -std=c11 -fno-fast-math -ffp-contract=off -fexcess-precision=standard
	.text
.Ltext0:
	.cfi_sections	.debug_frame
	.file 0 "D:/ccl" "D:/ccl/docs/evidence/s3/assembly-01/cold.c"
	.section .rdata,"dr"
.LC0:
	.ascii "%lld\0"
.LC1:
	.ascii "E_OUTPUT\0"
	.text
	.p2align 4
	.def	print_i64;	.scl	3;	.type	32;	.endef
	.seh_proc	print_i64
print_i64:
.LVL0:
.LFB7026:
	.file 1 "D:/ccl/docs/evidence/s3/assembly-01/inputs/experiments/native-core/v2/runtime.h"
	.loc 1 152 45 view -0
	.cfi_startproc
	.loc 1 152 45 is_stmt 0 view .LVU1
	push	rdi	 #
	.seh_pushreg	rdi
	.cfi_def_cfa_offset 16
	.cfi_offset 5, -16
	push	rsi	 #
	.seh_pushreg	rsi
	.cfi_def_cfa_offset 24
	.cfi_offset 4, -24
	push	rbx	 #
	.seh_pushreg	rbx
	.cfi_def_cfa_offset 32
	.cfi_offset 3, -32
	sub	rsp, 64	 #,
	.seh_stackalloc	64
	.cfi_def_cfa_offset 96
	.seh_endprologue
	.loc 1 152 47 is_stmt 1 view .LVU2
	.loc 1 152 62 view .LVU3
	lea	r8, .LC0[rip]	 #,
	lea	rsi, 32[rsp]	 # tmp111,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:152: static void print_i64(Context *c,int64_t n) { char line[32]; snprintf(line,sizeof(line),"%" PRId64,n); append_line(c,line); }
	.loc 1 152 45 is_stmt 0 view .LVU4
	mov	rbx, rcx	 # c, tmp130
	mov	r9, rdx	 # tmp131, n
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:152: static void print_i64(Context *c,int64_t n) { char line[32]; snprintf(line,sizeof(line),"%" PRId64,n); append_line(c,line); }
	.loc 1 152 62 view .LVU5
	mov	edx, 32	 #,
.LVL1:
	.loc 1 152 62 view .LVU6
	mov	rcx, rsi	 #, tmp111
.LVL2:
	.loc 1 152 62 view .LVU7
	call	snprintf	 #
.LVL3:
	.loc 1 152 104 is_stmt 1 discriminator 1 view .LVU8
.LBB125:
.LBI125:
	.loc 1 147 13 view .LVU9
.LBB126:
	.loc 1 148 5 view .LVU10
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:148:     size_t n=strlen(line);
	.loc 1 148 14 is_stmt 0 view .LVU11
	mov	rcx, rsi	 #, tmp111
	call	strlen	 #
.LVL4:
	.loc 1 149 5 is_stmt 1 view .LVU12
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:149:     if(n+1>c->output_limit-c->output_len) {fail(c,"E_OUTPUT");return;}
	.loc 1 149 29 is_stmt 0 view .LVU13
	mov	rcx, QWORD PTR 25760[rbx]	 # _10, c_4(D)->output_len
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:149:     if(n+1>c->output_limit-c->output_len) {fail(c,"E_OUTPUT");return;}
	.loc 1 149 27 view .LVU14
	mov	rdx, QWORD PTR 25752[rbx]	 # _11, c_4(D)->output_limit
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:149:     if(n+1>c->output_limit-c->output_len) {fail(c,"E_OUTPUT");return;}
	.loc 1 149 9 view .LVU15
	lea	r8, 1[rax]	 # _8,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:149:     if(n+1>c->output_limit-c->output_len) {fail(c,"E_OUTPUT");return;}
	.loc 1 149 27 view .LVU16
	sub	rdx, rcx	 # _11, _10
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:149:     if(n+1>c->output_limit-c->output_len) {fail(c,"E_OUTPUT");return;}
	.loc 1 149 7 view .LVU17
	cmp	rdx, r8	 # _11, _8
	jnb	.L2	 #,
	.loc 1 149 44 is_stmt 1 discriminator 1 view .LVU18
.LVL5:
.LBB127:
.LBI127:
	.loc 1 53 13 view .LVU19
.LBB128:
	.loc 1 53 50 view .LVU20
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU21
	cmp	QWORD PTR [rbx], 0	 # c_4(D)->fault,
	je	.L5	 #,
.LVL6:
.L1:
	.loc 1 53 53 view .LVU22
.LBE128:
.LBE127:
.LBE126:
.LBE125:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:152: static void print_i64(Context *c,int64_t n) { char line[32]; snprintf(line,sizeof(line),"%" PRId64,n); append_line(c,line); }
	.loc 1 152 125 view .LVU23
	add	rsp, 64	 #,
	.cfi_remember_state
	.cfi_def_cfa_offset 32
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 24
.LVL7:
	.loc 1 152 125 view .LVU24
	pop	rsi	 #
	.cfi_restore 4
	.cfi_def_cfa_offset 16
	pop	rdi	 #
	.cfi_restore 5
	.cfi_def_cfa_offset 8
	ret	
.LVL8:
.L2:
	.cfi_restore_state
.LBB133:
.LBB131:
	.loc 1 150 5 is_stmt 1 view .LVU25
	lea	rdx, 25768[rbx+rcx]	 # _14,
	mov	ecx, eax	 # n, tmp114
	mov	rdi, rdx	 # _14, _14
	rep movsb
.LVL9:
	.loc 1 150 45 discriminator 1 view .LVU26
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:150:     memcpy(c->output+c->output_len,line,n); c->output_len+=n; c->output[c->output_len++]='\n';
	.loc 1 150 58 is_stmt 0 discriminator 1 view .LVU27
	add	rax, QWORD PTR 25760[rbx]	 # _16, c_4(D)->output_len
.LVL10:
	.loc 1 150 63 is_stmt 1 discriminator 1 view .LVU28
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:150:     memcpy(c->output+c->output_len,line,n); c->output_len+=n; c->output[c->output_len++]='\n';
	.loc 1 150 86 is_stmt 0 discriminator 1 view .LVU29
	lea	rdx, 1[rax]	 # tmp128,
	mov	QWORD PTR 25760[rbx], rdx	 # c_4(D)->output_len, tmp128
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:150:     memcpy(c->output+c->output_len,line,n); c->output_len+=n; c->output[c->output_len++]='\n';
	.loc 1 150 89 discriminator 1 view .LVU30
	mov	BYTE PTR 25768[rbx+rax], 10	 # c_4(D)->output[_16],
.LVL11:
	.loc 1 150 89 discriminator 1 view .LVU31
.LBE131:
.LBE133:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:152: static void print_i64(Context *c,int64_t n) { char line[32]; snprintf(line,sizeof(line),"%" PRId64,n); append_line(c,line); }
	.loc 1 152 125 view .LVU32
	jmp	.L1	 #
.LVL12:
.L5:
.LBB134:
.LBB132:
.LBB130:
.LBB129:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU33
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU34
	lea	rax, .LC1[rip]	 # tmp136,
.LVL13:
	.loc 1 53 73 discriminator 1 view .LVU35
	mov	QWORD PTR [rbx], rax	 # c_4(D)->fault, tmp136
	jmp	.L1	 #
.LBE129:
.LBE130:
.LBE132:
.LBE134:
	.cfi_endproc
.LFE7026:
	.seh_endproc
	.p2align 4
	.def	now_ns;	.scl	3;	.type	32;	.endef
	.seh_proc	now_ns
now_ns:
.LFB7003:
	.loc 1 44 28 is_stmt 1 view -0
	.cfi_startproc
	sub	rsp, 56	 #,
	.seh_stackalloc	56
	.cfi_def_cfa_offset 64
	.seh_endprologue
	.loc 1 46 5 view .LVU37
	.loc 1 46 25 view .LVU38
	lea	rcx, 32[rsp]	 # tmp104,
	call	[QWORD PTR __imp_QueryPerformanceCounter[rip]]	 #
.LVL14:
	.loc 1 46 54 discriminator 1 view .LVU39
	lea	rcx, 40[rsp]	 # tmp106,
	call	[QWORD PTR __imp_QueryPerformanceFrequency[rip]]	 #
.LVL15:
	.loc 1 47 5 view .LVU40
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:47:     return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
	.loc 1 47 12 is_stmt 0 view .LVU41
	pxor	xmm0, xmm0	 # _2
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:47:     return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
	.loc 1 47 39 view .LVU42
	pxor	xmm1, xmm1	 # _5
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:47:     return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
	.loc 1 47 12 view .LVU43
	cvtsi2sd	xmm0, QWORD PTR 32[rsp]	 # _2, n.QuadPart
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:47:     return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
	.loc 1 47 31 view .LVU44
	mulsd	xmm0, QWORD PTR .LC2[rip]	 # _3,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:47:     return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
	.loc 1 47 39 view .LVU45
	cvtsi2sd	xmm1, QWORD PTR 40[rsp]	 # _5, f.QuadPart
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:47:     return (double)n.QuadPart * 1e9 / (double)f.QuadPart;
	.loc 1 47 37 view .LVU46
	divsd	xmm0, xmm1	 # <retval>, _5
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:52: }
	.loc 1 52 1 view .LVU47
	add	rsp, 56	 #,
	.cfi_def_cfa_offset 8
	ret	
	.cfi_endproc
.LFE7003:
	.seh_endproc
	.section .rdata,"dr"
.LC3:
	.ascii "E_QUOTA\0"
.LC4:
	.ascii "E_ALLOC\0"
	.text
	.p2align 4
	.def	allocate_ref;	.scl	3;	.type	32;	.endef
	.seh_proc	allocate_ref
allocate_ref:
.LVL16:
.LFB7013:
	.loc 1 92 49 is_stmt 1 view -0
	.cfi_startproc
	.loc 1 92 49 is_stmt 0 view .LVU49
	push	r13	 #
	.seh_pushreg	r13
	.cfi_def_cfa_offset 16
	.cfi_offset 13, -16
	push	r12	 #
	.seh_pushreg	r12
	.cfi_def_cfa_offset 24
	.cfi_offset 12, -24
	push	rbp	 #
	.seh_pushreg	rbp
	.cfi_def_cfa_offset 32
	.cfi_offset 6, -32
	push	rdi	 #
	.seh_pushreg	rdi
	.cfi_def_cfa_offset 40
	.cfi_offset 5, -40
	push	rsi	 #
	.seh_pushreg	rsi
	.cfi_def_cfa_offset 48
	.cfi_offset 4, -48
	push	rbx	 #
	.seh_pushreg	rbx
	.cfi_def_cfa_offset 56
	.cfi_offset 3, -56
	sub	rsp, 40	 #,
	.seh_stackalloc	40
	.cfi_def_cfa_offset 96
	.seh_endprologue
	.loc 1 93 5 is_stmt 1 view .LVU50
	.loc 1 94 5 view .LVU51
.LVL17:
	.loc 1 94 28 view .LVU52
	mov	rax, QWORD PTR 25688[rdx]	 # tmp159, c_19(D)->attempts
	add	rax, 1	 # _2,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 8 is_stmt 0 view .LVU53
	mov	rdi, r8	 # tmp157, n
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:94:     Ref none={NULL,false}; ++c->attempts;
	.loc 1 94 28 view .LVU54
	mov	QWORD PTR 25688[rdx], rax	 # c_19(D)->attempts, _2
	.loc 1 95 5 is_stmt 1 view .LVU55
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:92: static Ref allocate_ref(Context *c, uint64_t n) {
	.loc 1 92 49 is_stmt 0 view .LVU56
	mov	r12, rcx	 # .result_ptr, tmp150
	mov	rbx, rdx	 # c, tmp151
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 8 view .LVU57
	shr	rdi, 61	 # tmp157,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:92: static Ref allocate_ref(Context *c, uint64_t n) {
	.loc 1 92 49 view .LVU58
	mov	rsi, r8	 # n, tmp152
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 8 view .LVU59
	jne	.L8	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 39 discriminator 2 view .LVU60
	mov	rbp, QWORD PTR 25720[rdx]	 # _5, c_19(D)->live_bytes
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 37 discriminator 2 view .LVU61
	mov	rdx, QWORD PTR 25680[rdx]	 # _6, c_19(D)->quota
.LVL18:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 26 discriminator 2 view .LVU62
	lea	r13, 0[0+r8*8]	 # _3,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 37 discriminator 2 view .LVU63
	sub	rdx, rbp	 # _6, _5
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 22 discriminator 2 view .LVU64
	cmp	rdx, r13	 # _6, _3
	jb	.L8	 #,
	.loc 1 96 5 is_stmt 1 view .LVU65
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:96:     if (c->fail_allocation==c->attempts) { fail(c,"E_ALLOC"); return none; }
	.loc 1 96 8 is_stmt 0 view .LVU66
	cmp	rax, QWORD PTR 25696[rbx]	 # _2, c_19(D)->fail_allocation
	je	.L22	 #,
	.loc 1 97 5 is_stmt 1 view .LVU67
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:97:     Buffer *b=(Buffer*)malloc(sizeof(Buffer));
	.loc 1 97 24 is_stmt 0 view .LVU68
	mov	ecx, 24	 #,
.LVL19:
	.loc 1 97 24 view .LVU69
	call	malloc	 #
.LVL20:
	.loc 1 97 24 view .LVU70
	mov	rdi, rax	 # b, tmp153
.LVL21:
	.loc 1 98 5 is_stmt 1 view .LVU71
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:98:     if (!b) { fail(c,"E_ALLOC"); return none; }
	.loc 1 98 8 is_stmt 0 view .LVU72
	test	rax, rax	 # b
	je	.L22	 #,
	.loc 1 99 5 is_stmt 1 view .LVU73
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:99:     b->data=n ? (int64_t*)calloc((size_t)n,8) : NULL;
	.loc 1 99 47 is_stmt 0 view .LVU74
	test	rsi, rsi	 # n
	jne	.L17	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:99:     b->data=n ? (int64_t*)calloc((size_t)n,8) : NULL;
	.loc 1 99 12 discriminator 4 view .LVU75
	xor	eax, eax	 #
.LVL22:
	.loc 1 99 12 discriminator 4 view .LVU76
	mov	QWORD PTR [rdi], rax	 # b_23->data,
	.loc 1 100 5 is_stmt 1 view .LVU77
.L18:
	.loc 1 101 5 view .LVU78
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:101:     b->len=(size_t)n; b->id=++c->next_id;
	.loc 1 101 11 is_stmt 0 view .LVU79
	mov	QWORD PTR 8[rdi], rsi	 # b_23->len, n
	.loc 1 101 23 is_stmt 1 view .LVU80
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 5 is_stmt 0 view .LVU81
	mov	esi, 1	 # tmp137,
.LVL23:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:101:     b->len=(size_t)n; b->id=++c->next_id;
	.loc 1 101 29 view .LVU82
	mov	rax, QWORD PTR 25672[rbx]	 # tmp164, c_19(D)->next_id
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 55 view .LVU83
	add	rbp, r13	 # _14, _3
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 5 view .LVU84
	movdqu	xmm1, XMMWORD PTR 25704[rbx]	 # tmp166, MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_19(D) + 25704B]
	movq	xmm0, rsi	 # tmp137, tmp137
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 55 view .LVU85
	mov	QWORD PTR 25720[rbx], rbp	 # c_19(D)->live_bytes, _14
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 5 view .LVU86
	punpcklqdq	xmm0, xmm0	 # tmp136
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:101:     b->len=(size_t)n; b->id=++c->next_id;
	.loc 1 101 29 view .LVU87
	add	rax, 1	 # _9,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 5 view .LVU88
	paddq	xmm0, xmm1	 # vect__11.91_61, tmp166
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:101:     b->len=(size_t)n; b->id=++c->next_id;
	.loc 1 101 28 view .LVU89
	mov	QWORD PTR 25672[rbx], rax	 # c_19(D)->next_id, _9
	mov	QWORD PTR 16[rdi], rax	 # b_23->id, _9
	.loc 1 102 5 is_stmt 1 view .LVU90
	.loc 1 102 23 view .LVU91
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:102:     ++c->allocations; ++c->live_buffers; c->live_bytes+=(size_t)n*8;
	.loc 1 102 5 is_stmt 0 view .LVU92
	movups	XMMWORD PTR 25704[rbx], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_19(D) + 25704B], vect__11.91_61
	.loc 1 102 42 is_stmt 1 view .LVU93
	.loc 1 103 5 view .LVU94
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:103:     if (c->peak_bytes<c->live_bytes) c->peak_bytes=c->live_bytes;
	.loc 1 103 8 is_stmt 0 view .LVU95
	cmp	QWORD PTR 25728[rbx], rbp	 # c_19(D)->peak_bytes, _14
	jnb	.L19	 #,
	.loc 1 103 38 is_stmt 1 discriminator 1 view .LVU96
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:103:     if (c->peak_bytes<c->live_bytes) c->peak_bytes=c->live_bytes;
	.loc 1 103 51 is_stmt 0 discriminator 1 view .LVU97
	mov	QWORD PTR 25728[rbx], rbp	 # c_19(D)->peak_bytes, _14
.L19:
	.loc 1 104 5 is_stmt 1 view .LVU98
.LVL24:
.LBB148:
.LBI148:
	.loc 1 57 13 view .LVU99
.LBB149:
	.loc 1 58 5 view .LVU100
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 7 is_stmt 0 view .LVU101
	cmp	BYTE PTR 48[rbx], 0	 # c_19(D)->record_events,
	je	.L20	 #,
.LVL25:
.LBB150:
.LBI150:
	.loc 1 57 13 is_stmt 1 view .LVU102
.LBB151:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 29 is_stmt 0 discriminator 1 view .LVU103
	mov	rdx, QWORD PTR 40[rbx]	 # _62, c_19(D)->event_len
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 25 discriminator 1 view .LVU104
	cmp	rdx, 1023	 # _62,
	ja	.L20	 #,
.LBB152:
	.loc 1 58 47 is_stmt 1 discriminator 2 view .LVU105
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 69 is_stmt 0 discriminator 2 view .LVU106
	lea	rcx, 1[rdx]	 # tmp138,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 72 discriminator 2 view .LVU107
	imul	rdx, rdx, 24	 # tmp139, _62,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 69 discriminator 2 view .LVU108
	mov	QWORD PTR 40[rbx], rcx	 # c_19(D)->event_len, tmp138
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 72 discriminator 2 view .LVU109
	add	rbx, rdx	 # tmp140, tmp139
.LVL26:
	.loc 1 58 72 discriminator 2 view .LVU110
	mov	BYTE PTR 1080[rbx], 1	 # c_19(D)->events[_62].allocation,
	mov	QWORD PTR 1088[rbx], rax	 # c_19(D)->events[_62].id, _9
	mov	QWORD PTR 1096[rbx], r13	 # c_19(D)->events[_62].bytes, _3
.LVL27:
.L20:
	.loc 1 58 72 discriminator 2 view .LVU111
.LBE152:
.LBE151:
.LBE150:
.LBE149:
.LBE148:
	.loc 1 105 5 is_stmt 1 view .LVU112
	.loc 1 105 21 view .LVU113
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:105:     Ref r={b,true}; return r;
	.loc 1 105 28 is_stmt 0 view .LVU114
	mov	eax, 1	 # _69,
	jmp	.L12	 #
.LVL28:
.L8:
	.loc 1 95 55 is_stmt 1 discriminator 3 view .LVU115
.LBB153:
.LBI153:
	.loc 1 53 13 view .LVU116
.LBB154:
	.loc 1 53 50 view .LVU117
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU118
	cmp	QWORD PTR [rbx], 0	 # c_19(D)->fault,
	je	.L23	 #,
.LVL29:
.L11:
	.loc 1 53 53 view .LVU119
.LBE154:
.LBE153:
	.loc 1 95 74 is_stmt 1 discriminator 1 view .LVU120
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 81 is_stmt 0 view .LVU121
	xor	edi, edi	 # b
	xor	eax, eax	 # _69
.LVL30:
.L12:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 81 discriminator 1 view .LVU122
	mov	BYTE PTR 8[r12], al	 # MEM <unsigned char> [(struct  *)&<retval> + 8B], _69
.LVL31:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:106: }
	.loc 1 106 1 view .LVU123
	mov	rax, r12	 #, .result_ptr
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:95:     if (n>SIZE_MAX/8 || n*8>c->quota-c->live_bytes) { fail(c,"E_QUOTA"); return none; }
	.loc 1 95 81 discriminator 1 view .LVU124
	mov	QWORD PTR [r12], rdi	 # <retval>.buffer, b
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:106: }
	.loc 1 106 1 view .LVU125
	add	rsp, 40	 #,
	.cfi_remember_state
	.cfi_def_cfa_offset 56
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 48
	pop	rsi	 #
	.cfi_restore 4
	.cfi_def_cfa_offset 40
	pop	rdi	 #
	.cfi_restore 5
	.cfi_def_cfa_offset 32
	pop	rbp	 #
	.cfi_restore 6
	.cfi_def_cfa_offset 24
	pop	r12	 #
	.cfi_restore 12
	.cfi_def_cfa_offset 16
.LVL32:
	.loc 1 106 1 view .LVU126
	pop	r13	 #
	.cfi_restore 13
	.cfi_def_cfa_offset 8
	ret	
.LVL33:
.L23:
	.cfi_restore_state
.LBB156:
.LBB155:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU127
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU128
	lea	rax, .LC3[rip]	 # tmp162,
	mov	QWORD PTR [rbx], rax	 # c_19(D)->fault, tmp162
	jmp	.L11	 #
.LVL34:
.L17:
	.loc 1 53 73 discriminator 1 view .LVU129
.LBE155:
.LBE156:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:99:     b->data=n ? (int64_t*)calloc((size_t)n,8) : NULL;
	.loc 1 99 27 discriminator 1 view .LVU130
	mov	edx, 8	 #,
	mov	rcx, rsi	 #, n
	call	calloc	 #
.LVL35:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:99:     b->data=n ? (int64_t*)calloc((size_t)n,8) : NULL;
	.loc 1 99 12 discriminator 4 view .LVU131
	mov	QWORD PTR [rdi], rax	 # b_23->data, tmp131
	.loc 1 100 5 is_stmt 1 view .LVU132
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:100:     if (n && !b->data) { free(b); fail(c,"E_ALLOC"); return none; }
	.loc 1 100 11 is_stmt 0 discriminator 1 view .LVU133
	test	rax, rax	 # tmp131
	jne	.L18	 #,
	.loc 1 100 26 is_stmt 1 discriminator 2 view .LVU134
	mov	rcx, rdi	 #, b
	call	free	 #
.LVL36:
	.loc 1 100 35 discriminator 1 view .LVU135
.LBB157:
.LBI157:
	.loc 1 53 13 view .LVU136
.LBB158:
	.loc 1 53 50 view .LVU137
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU138
	cmp	QWORD PTR [rbx], 0	 # c_19(D)->fault,
	jne	.L11	 #,
.LVL37:
.L16:
	.loc 1 53 53 view .LVU139
.LBE158:
.LBE157:
.LBB159:
.LBB160:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU140
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU141
	lea	rax, .LC4[rip]	 # tmp163,
	mov	QWORD PTR [rbx], rax	 # c_19(D)->fault, tmp163
	jmp	.L11	 #
.L22:
	.loc 1 53 73 discriminator 1 view .LVU142
.LBE160:
.LBE159:
	.loc 1 96 44 is_stmt 1 discriminator 1 view .LVU143
.LVL38:
.LBB162:
.LBI159:
	.loc 1 53 13 view .LVU144
.LBB161:
	.loc 1 53 50 view .LVU145
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU146
	cmp	QWORD PTR [rbx], 0	 # c_19(D)->fault,
	jne	.L11	 #,
	jmp	.L16	 #
.LBE161:
.LBE162:
	.cfi_endproc
.LFE7013:
	.seh_endproc
	.section .rdata,"dr"
.LC6:
	.ascii "E_STEPS\0"
	.text
	.p2align 4
	.def	tick;	.scl	3;	.type	32;	.endef
	.seh_proc	tick
tick:
.LVL39:
.LFB7007:
	.loc 1 60 30 is_stmt 1 view -0
	.cfi_startproc
	.loc 1 60 30 is_stmt 0 view .LVU148
	.seh_endprologue
	.loc 1 61 5 is_stmt 1 view .LVU149
	.loc 1 62 5 view .LVU150
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:62:     if (c->steps>=c->step_limit) { fail(c,"E_STEPS"); return false; }
	.loc 1 62 10 is_stmt 0 view .LVU151
	mov	rax, QWORD PTR 25656[rcx]	 # _1, c_7(D)->steps
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:62:     if (c->steps>=c->step_limit) { fail(c,"E_STEPS"); return false; }
	.loc 1 62 8 view .LVU152
	cmp	rax, QWORD PTR 25664[rcx]	 # _1, c_7(D)->step_limit
	jnb	.L28	 #,
	.loc 1 63 5 is_stmt 1 view .LVU153
	add	rax, 1	 # tmp105,
	mov	QWORD PTR 25656[rcx], rax	 # c_7(D)->steps, tmp105
	.loc 1 63 17 view .LVU154
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:63:     ++c->steps; return true;
	.loc 1 63 24 is_stmt 0 view .LVU155
	mov	eax, 1	 # <retval>,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:64: }
	.loc 1 64 1 view .LVU156
	ret	
	.p2align 4,,10
	.p2align 3
.L28:
.LVL40:
.LBB167:
.LBI167:
	.loc 1 60 13 is_stmt 1 view .LVU157
.LBB168:
	.loc 1 62 36 discriminator 1 view .LVU158
.LBB169:
.LBI169:
	.loc 1 53 13 view .LVU159
.LBB170:
	.loc 1 53 50 view .LVU160
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU161
	cmp	QWORD PTR [rcx], 0	 # c_7(D)->fault,
	je	.L29	 #,
.LBE170:
.LBE169:
.LBE168:
.LBE167:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:60: static bool tick(Context *c) {
	.loc 1 60 30 view .LVU162
	xor	eax, eax	 # <retval>
.L30:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:64: }
	.loc 1 64 1 view .LVU163
	ret	
	.p2align 4,,10
	.p2align 3
.L29:
.LBB174:
.LBB173:
.LBB172:
.LBB171:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU164
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU165
	lea	rax, .LC6[rip]	 # tmp111,
	mov	QWORD PTR [rcx], rax	 # c_7(D)->fault, tmp111
.LBE171:
.LBE172:
.LBE173:
.LBE174:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:60: static bool tick(Context *c) {
	.loc 1 60 30 view .LVU166
	xor	eax, eax	 # <retval>
	jmp	.L30	 #
	.cfi_endproc
.LFE7007:
	.seh_endproc
	.section .rdata,"dr"
.LC7:
	.ascii "E_BOUNDS\0"
	.text
	.p2align 4
	.def	get_i64.isra.0;	.scl	3;	.type	32;	.endef
	.seh_proc	get_i64.isra.0
get_i64.isra.0:
.LVL41:
.LFB7038:
	.loc 1 126 16 is_stmt 1 view -0
	.cfi_startproc
	.loc 1 126 16 is_stmt 0 view .LVU168
	.seh_endprologue
.LVL42:
	.loc 1 126 58 is_stmt 1 view .LVU169
.LBB183:
.LBI183:
	.loc 1 123 13 view .LVU170
.LBB184:
	.loc 1 124 5 view .LVU171
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:124:     if (index<0 || (uint64_t)index>=r.buffer->len) {fail(c,"E_BOUNDS");return false;} return true;
	.loc 1 124 8 is_stmt 0 view .LVU172
	test	r8, r8	 # index
	js	.L32	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:124:     if (index<0 || (uint64_t)index>=r.buffer->len) {fail(c,"E_BOUNDS");return false;} return true;
	.loc 1 124 17 discriminator 2 view .LVU173
	cmp	r8, QWORD PTR 8[rdx]	 # index, ISRA.98_15(D)->len
	jnb	.L32	 #,
.LVL43:
	.loc 1 124 17 discriminator 2 view .LVU174
.LBE184:
.LBE183:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:126: static int64_t get_i64(Context *c,Ref r,int64_t index) { return index_ok(c,r,index) ? r.buffer->data[index] : 0; }
	.loc 1 126 109 discriminator 1 view .LVU175
	mov	rax, QWORD PTR [rdx]	 # ISRA.98_15(D)->data, ISRA.98_15(D)->data
	mov	rax, QWORD PTR [rax+r8*8]	 # <retval>, *_10
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:126: static int64_t get_i64(Context *c,Ref r,int64_t index) { return index_ok(c,r,index) ? r.buffer->data[index] : 0; }
	.loc 1 126 114 view .LVU176
	ret	
.LVL44:
	.p2align 4,,10
	.p2align 3
.L32:
.LBB195:
.LBB193:
.LBB185:
.LBI185:
	.loc 1 123 13 is_stmt 1 view .LVU177
.LBB186:
	.loc 1 124 53 discriminator 3 view .LVU178
.LBB187:
.LBI187:
	.loc 1 53 13 view .LVU179
.LBB188:
	.loc 1 53 50 view .LVU180
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU181
	cmp	QWORD PTR [rcx], 0	 # c_5(D)->fault,
	je	.L36	 #,
.LBE188:
.LBE187:
.LBE186:
.LBE185:
.LBE193:
.LBE195:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:126: static int64_t get_i64(Context *c,Ref r,int64_t index) { return index_ok(c,r,index) ? r.buffer->data[index] : 0; }
	.loc 1 126 109 discriminator 2 view .LVU182
	xor	eax, eax	 # <retval>
.L37:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:126: static int64_t get_i64(Context *c,Ref r,int64_t index) { return index_ok(c,r,index) ? r.buffer->data[index] : 0; }
	.loc 1 126 114 view .LVU183
	ret	
	.p2align 4,,10
	.p2align 3
.L36:
.LBB196:
.LBB194:
.LBB192:
.LBB191:
.LBB190:
.LBB189:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU184
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU185
	lea	rax, .LC7[rip]	 # tmp117,
	mov	QWORD PTR [rcx], rax	 # c_5(D)->fault, tmp117
.LBE189:
.LBE190:
.LBE191:
.LBE192:
.LBE194:
.LBE196:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:126: static int64_t get_i64(Context *c,Ref r,int64_t index) { return index_ok(c,r,index) ? r.buffer->data[index] : 0; }
	.loc 1 126 109 discriminator 2 view .LVU186
	xor	eax, eax	 # <retval>
	jmp	.L37	 #
	.cfi_endproc
.LFE7038:
	.seh_endproc
	.p2align 4
	.def	drop_ref;	.scl	3;	.type	32;	.endef
	.seh_proc	drop_ref
drop_ref:
.LVL45:
.LFB7008:
	.loc 1 65 42 is_stmt 1 view -0
	.cfi_startproc
	.loc 1 65 42 is_stmt 0 view .LVU188
	push	rbx	 #
	.seh_pushreg	rbx
	.cfi_def_cfa_offset 16
	.cfi_offset 3, -16
	sub	rsp, 32	 #,
	.seh_stackalloc	32
	.cfi_def_cfa_offset 48
	.seh_endprologue
	.loc 1 66 5 is_stmt 1 view .LVU189
	.loc 1 67 5 view .LVU190
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:67:     if (r->owns && r->buffer) {
	.loc 1 67 8 is_stmt 0 view .LVU191
	cmp	BYTE PTR 8[rdx], 0	 # r_17(D)->owns,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:65: static void drop_ref(Context *c, Ref *r) {
	.loc 1 65 42 view .LVU192
	mov	rbx, rdx	 # r, tmp147
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:67:     if (r->owns && r->buffer) {
	.loc 1 67 8 view .LVU193
	je	.L39	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:67:     if (r->owns && r->buffer) {
	.loc 1 67 21 discriminator 1 view .LVU194
	mov	rax, QWORD PTR [rdx]	 # _2, r_17(D)->buffer
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:67:     if (r->owns && r->buffer) {
	.loc 1 67 17 discriminator 1 view .LVU195
	test	rax, rax	 # _2
	je	.L39	 #,
	.loc 1 68 9 is_stmt 1 view .LVU196
.LVL46:
.LBB204:
.LBI204:
	.loc 1 57 13 view .LVU197
.LBB205:
	.loc 1 58 5 view .LVU198
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 7 is_stmt 0 view .LVU199
	cmp	BYTE PTR 48[rcx], 0	 # c_18(D)->record_events,
	je	.L40	 #,
.LVL47:
.LBB206:
.LBI206:
	.loc 1 57 13 is_stmt 1 view .LVU200
.LBB207:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 29 is_stmt 0 discriminator 1 view .LVU201
	mov	rdx, QWORD PTR 40[rcx]	 # _29, c_18(D)->event_len
.LVL48:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 25 discriminator 1 view .LVU202
	cmp	rdx, 1023	 # _29,
	ja	.L40	 #,
.LBE207:
.LBE206:
.LBE205:
.LBE204:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:68:         event(c,false,r->buffer->id,0);
	.loc 1 68 9 view .LVU203
	mov	r8, QWORD PTR 16[rax]	 # _3, _2->id
.LBB212:
.LBB211:
.LBB210:
.LBB209:
.LBB208:
	.loc 1 58 47 is_stmt 1 discriminator 2 view .LVU204
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 69 is_stmt 0 discriminator 2 view .LVU205
	lea	r9, 1[rdx]	 # tmp117,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 72 discriminator 2 view .LVU206
	lea	rdx, [rdx+rdx*2]	 # tmp120,
	lea	rdx, [rcx+rdx*8]	 # tmp122,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 69 discriminator 2 view .LVU207
	mov	QWORD PTR 40[rcx], r9	 # c_18(D)->event_len, tmp117
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 72 discriminator 2 view .LVU208
	mov	BYTE PTR 1080[rdx], 0	 # c_18(D)->events[_29].allocation,
	mov	QWORD PTR 1088[rdx], r8	 # c_18(D)->events[_29].id, _3
	mov	QWORD PTR 1096[rdx], 0	 # c_18(D)->events[_29].bytes,
.LVL49:
.L40:
	.loc 1 58 72 discriminator 2 view .LVU209
.LBE208:
.LBE209:
.LBE210:
.LBE211:
.LBE212:
	.loc 1 69 9 is_stmt 1 view .LVU210
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 38 is_stmt 0 view .LVU211
	mov	rdx, QWORD PTR 8[rax]	 # tmp149, _2->len
	mov	r10, -1	 # tmp140,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 45 view .LVU212
	movdqu	xmm0, XMMWORD PTR 25712[rcx]	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_18(D) + 25712B], MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_18(D) + 25712B]
	movq	xmm1, r10	 # tmp140, tmp140
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 61 view .LVU213
	add	QWORD PTR 25736[rcx], 1	 # c_18(D)->freed,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 38 view .LVU214
	sal	rdx, 3	 # _7,
	movq	xmm3, rdx	 # _7, _7
	punpcklqdq	xmm1, xmm3	 # tmp137, _7
	.loc 1 69 42 is_stmt 1 view .LVU215
	movdqa	xmm2, xmm1	 # vect__10.107_38, tmp137
	paddq	xmm2, xmm0	 # vect__10.107_38, MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_18(D) + 25712B]
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 22 is_stmt 0 view .LVU216
	psubq	xmm0, xmm1	 # vect__8.108_39, tmp137
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 42 view .LVU217
	movsd	xmm0, xmm2	 # vect__8.108_39, vect__10.107_38
	movups	XMMWORD PTR 25712[rcx], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_18(D) + 25712B], vect__8.108_39
	.loc 1 69 61 is_stmt 1 view .LVU218
	.loc 1 70 9 view .LVU219
	mov	rcx, QWORD PTR [rax]	 # _2->data, _2->data
.LVL50:
	.loc 1 70 9 is_stmt 0 view .LVU220
	call	free	 #
.LVL51:
	.loc 1 70 32 is_stmt 1 discriminator 1 view .LVU221
	mov	rcx, QWORD PTR [rbx]	 # r_17(D)->buffer, r_17(D)->buffer
	call	free	 #
.LVL52:
.L39:
	.loc 1 72 5 view .LVU222
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:72:     r->buffer=NULL; r->owns=false;
	.loc 1 72 14 is_stmt 0 view .LVU223
	mov	QWORD PTR [rbx], 0	 # r_17(D)->buffer,
	.loc 1 72 21 is_stmt 1 view .LVU224
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:72:     r->buffer=NULL; r->owns=false;
	.loc 1 72 28 is_stmt 0 view .LVU225
	mov	BYTE PTR 8[rbx], 0	 # r_17(D)->owns,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:73: }
	.loc 1 73 1 view .LVU226
	add	rsp, 32	 #,
	.cfi_def_cfa_offset 16
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 8
.LVL53:
	.loc 1 73 1 view .LVU227
	ret	
	.cfi_endproc
.LFE7008:
	.seh_endproc
	.p2align 4
	.def	clear_refs;	.scl	3;	.type	32;	.endef
	.seh_proc	clear_refs
clear_refs:
.LVL54:
.LFB7009:
	.loc 1 74 58 is_stmt 1 view -0
	.cfi_startproc
	.loc 1 74 58 is_stmt 0 view .LVU229
	push	rdi	 #
	.seh_pushreg	rdi
	.cfi_def_cfa_offset 16
	.cfi_offset 5, -16
	push	rsi	 #
	.seh_pushreg	rsi
	.cfi_def_cfa_offset 24
	.cfi_offset 4, -24
	push	rbx	 #
	.seh_pushreg	rbx
	.cfi_def_cfa_offset 32
	.cfi_offset 3, -32
	sub	rsp, 32	 #,
	.seh_stackalloc	32
	.cfi_def_cfa_offset 64
	.seh_endprologue
	mov	rdi, rcx	 # c, tmp121
	mov	rbx, rdx	 # refs, tmp122
	mov	rsi, r8	 # n, tmp123
.LVL55:
	.p2align 4
	.p2align 3
.L48:
	.loc 1 75 5 is_stmt 1 view .LVU230
.LBB213:
	.loc 1 76 9 view .LVU231
	.loc 1 76 24 view .LVU232
	.loc 1 77 9 view .LVU233
.LBB214:
	.loc 1 77 14 view .LVU234
	.loc 1 77 26 discriminator 7 view .LVU235
.LBE214:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:76:         size_t best=n; uint64_t id=0;
	.loc 1 76 16 is_stmt 0 view .LVU236
	mov	r8, rsi	 # best, n
.LBB215:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 21 view .LVU237
	xor	eax, eax	 # i
.LBE215:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:76:         size_t best=n; uint64_t id=0;
	.loc 1 76 33 view .LVU238
	xor	ecx, ecx	 # id
.LVL56:
	.p2align 4
	.p2align 3
.L46:
.LBB216:
	.loc 1 77 36 is_stmt 1 discriminator 8 view .LVU239
	.loc 1 77 60 discriminator 8 view .LVU240
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 68 is_stmt 0 discriminator 8 view .LVU241
	mov	rdx, QWORD PTR [rbx+rax*8]	 # _3, MEM[(struct Ref * *)refs_23(D) + i_38 * 8]
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 63 discriminator 8 view .LVU242
	cmp	BYTE PTR 8[rdx], 0	 # _3->owns,
	je	.L45	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 88 discriminator 2 view .LVU243
	mov	rdx, QWORD PTR [rdx]	 # _5, _3->buffer
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 78 discriminator 2 view .LVU244
	test	rdx, rdx	 # _5
	je	.L45	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 115 discriminator 4 view .LVU245
	mov	rdx, QWORD PTR 16[rdx]	 # _6, _5->id
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:77:         for (size_t i=0;i<n;++i) { PROFILE(cleanup_scans); if (refs[i]->owns && refs[i]->buffer && refs[i]->buffer->id>id) {
	.loc 1 77 97 discriminator 4 view .LVU246
	cmp	rcx, rdx	 # id, _6
	jnb	.L45	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:78:             id=refs[i]->buffer->id; best=i;
	.loc 1 78 15 view .LVU247
	mov	rcx, rdx	 # id, _6
.LVL57:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:78:             id=refs[i]->buffer->id; best=i;
	.loc 1 78 41 view .LVU248
	mov	r8, rax	 # best, i
	.p2align 4
	.p2align 3
.L45:
.LVL58:
	.loc 1 77 29 is_stmt 1 discriminator 6 view .LVU249
	add	rax, 1	 # i,
.LVL59:
	.loc 1 77 26 discriminator 7 view .LVU250
	cmp	rsi, rax	 # n, i
	jne	.L46	 #,
.LBE216:
	.loc 1 80 9 view .LVU251
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:80:         if (best==n) break;
	.loc 1 80 12 is_stmt 0 view .LVU252
	cmp	r8, rsi	 # best, n
	je	.L47	 #,
	.loc 1 81 9 is_stmt 1 view .LVU253
	mov	rdx, QWORD PTR [rbx+r8*8]	 # *_8, *_8
	mov	rcx, rdi	 #, c
.LVL60:
	.loc 1 81 9 is_stmt 0 view .LVU254
	call	drop_ref	 #
.LVL61:
	.loc 1 81 9 view .LVU255
.LBE213:
	.loc 1 75 5 is_stmt 1 view .LVU256
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:75:     for (;;) {
	.loc 1 75 14 is_stmt 0 view .LVU257
	jmp	.L48	 #
.LVL62:
	.p2align 4,,10
	.p2align 3
.L47:
	.loc 1 75 14 view .LVU258
	lea	rdx, [rbx+r8*8]	 # _31,
.LVL63:
	.loc 1 75 14 view .LVU259
	.p2align 5
	.p2align 4
	.p2align 3
.L49:
.LBB217:
	.loc 1 83 32 is_stmt 1 discriminator 3 view .LVU260
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:83:     for (size_t i=0;i<n;++i) { refs[i]->buffer=NULL; refs[i]->owns=false; }
	.loc 1 83 36 is_stmt 0 discriminator 3 view .LVU261
	mov	rax, QWORD PTR [rbx]	 # _12, MEM[(struct Ref * *)_44]
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:83:     for (size_t i=0;i<n;++i) { refs[i]->buffer=NULL; refs[i]->owns=false; }
	.loc 1 83 22 discriminator 1 view .LVU262
	add	rbx, 8	 # ivtmp.119,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:83:     for (size_t i=0;i<n;++i) { refs[i]->buffer=NULL; refs[i]->owns=false; }
	.loc 1 83 47 discriminator 3 view .LVU263
	mov	QWORD PTR [rax], 0	 # _12->buffer,
	.loc 1 83 54 is_stmt 1 discriminator 3 view .LVU264
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:83:     for (size_t i=0;i<n;++i) { refs[i]->buffer=NULL; refs[i]->owns=false; }
	.loc 1 83 67 is_stmt 0 discriminator 3 view .LVU265
	mov	BYTE PTR 8[rax], 0	 # _12->owns,
	.loc 1 83 25 is_stmt 1 discriminator 3 view .LVU266
	.loc 1 83 22 discriminator 1 view .LVU267
	cmp	rdx, rbx	 # _31, ivtmp.119
	jne	.L49	 #,
.LBE217:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:84: }
	.loc 1 84 1 is_stmt 0 view .LVU268
	add	rsp, 32	 #,
	.cfi_def_cfa_offset 32
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 24
	pop	rsi	 #
	.cfi_restore 4
	.cfi_def_cfa_offset 16
.LVL64:
	.loc 1 84 1 view .LVU269
	pop	rdi	 #
	.cfi_restore 5
	.cfi_def_cfa_offset 8
.LVL65:
	.loc 1 84 1 view .LVU270
	ret	
	.cfi_endproc
.LFE7009:
	.seh_endproc
	.p2align 4
	.def	put_ref;	.scl	3;	.type	32;	.endef
	.seh_proc	put_ref
put_ref:
.LVL66:
.LFB7010:
	.loc 1 85 53 is_stmt 1 view -0
	.cfi_startproc
	.loc 1 85 53 is_stmt 0 view .LVU272
	push	rdi	 #
	.seh_pushreg	rdi
	.cfi_def_cfa_offset 16
	.cfi_offset 5, -16
	push	rsi	 #
	.seh_pushreg	rsi
	.cfi_def_cfa_offset 24
	.cfi_offset 4, -24
	push	rbx	 #
	.seh_pushreg	rbx
	.cfi_def_cfa_offset 32
	.cfi_offset 3, -32
	sub	rsp, 32	 #,
	.seh_stackalloc	32
	.cfi_def_cfa_offset 64
	.seh_endprologue
	.loc 1 86 5 is_stmt 1 view .LVU273
	.loc 1 87 5 view .LVU274
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:87:     if(c->fault) { drop_ref(c,&value); return; }
	.loc 1 87 7 is_stmt 0 view .LVU275
	cmp	QWORD PTR [rcx], 0	 # c_4(D)->fault,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:85: static void put_ref(Context *c, Ref *to, Ref value) {
	.loc 1 85 53 view .LVU276
	mov	rsi, QWORD PTR [r8]	 # value, value
.LVL67:
	.loc 1 85 53 view .LVU277
	mov	rdi, QWORD PTR 8[r8]	 # value, value
.LVL68:
	.loc 1 85 53 view .LVU278
	mov	rbx, rdx	 # to, tmp151
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:87:     if(c->fault) { drop_ref(c,&value); return; }
	.loc 1 87 7 view .LVU279
	je	.L57	 #,
	.loc 1 87 20 is_stmt 1 discriminator 1 view .LVU280
.LVL69:
.LBB225:
.LBI225:
	.loc 1 65 13 view .LVU281
.LBB226:
	.loc 1 66 5 view .LVU282
	.loc 1 67 5 view .LVU283
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:67:     if (r->owns && r->buffer) {
	.loc 1 67 8 is_stmt 0 view .LVU284
	test	dil, dil	 # value
	je	.L56	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:67:     if (r->owns && r->buffer) {
	.loc 1 67 17 discriminator 1 view .LVU285
	test	rsi, rsi	 # value
	je	.L56	 #,
	.loc 1 68 9 is_stmt 1 view .LVU286
.LVL70:
.LBB227:
.LBI227:
	.loc 1 57 13 view .LVU287
.LBB228:
	.loc 1 58 5 view .LVU288
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 7 is_stmt 0 view .LVU289
	cmp	BYTE PTR 48[rcx], 0	 # c_4(D)->record_events,
	je	.L59	 #,
.LVL71:
.LBB229:
.LBI229:
	.loc 1 57 13 is_stmt 1 view .LVU290
.LBB230:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 29 is_stmt 0 discriminator 1 view .LVU291
	mov	rax, QWORD PTR 40[rcx]	 # _24, c_4(D)->event_len
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 25 discriminator 1 view .LVU292
	cmp	rax, 1023	 # _24,
	ja	.L59	 #,
.LBE230:
.LBE229:
.LBE228:
.LBE227:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:68:         event(c,false,r->buffer->id,0);
	.loc 1 68 9 view .LVU293
	mov	rdx, QWORD PTR 16[rsi]	 # _11, _10->id
.LVL72:
.LBB235:
.LBB234:
.LBB233:
.LBB232:
.LBB231:
	.loc 1 58 47 is_stmt 1 discriminator 2 view .LVU294
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 69 is_stmt 0 discriminator 2 view .LVU295
	lea	r8, 1[rax]	 # tmp120,
.LVL73:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 72 discriminator 2 view .LVU296
	lea	rax, [rax+rax*2]	 # tmp123,
	lea	rax, [rcx+rax*8]	 # tmp125,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 69 discriminator 2 view .LVU297
	mov	QWORD PTR 40[rcx], r8	 # c_4(D)->event_len, tmp120
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:58:     if(c->record_events && c->event_len<1024) c->events[c->event_len++]=(ResourceEvent){allocation,id,bytes};
	.loc 1 58 72 discriminator 2 view .LVU298
	mov	BYTE PTR 1080[rax], 0	 # c_4(D)->events[_24].allocation,
	mov	QWORD PTR 1088[rax], rdx	 # c_4(D)->events[_24].id, _11
	mov	QWORD PTR 1096[rax], 0	 # c_4(D)->events[_24].bytes,
.LVL74:
.L59:
	.loc 1 58 72 discriminator 2 view .LVU299
.LBE231:
.LBE232:
.LBE233:
.LBE234:
.LBE235:
	.loc 1 69 9 is_stmt 1 view .LVU300
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 38 is_stmt 0 view .LVU301
	mov	rax, QWORD PTR 8[rsi]	 # tmp154, _10->len
	mov	rdi, -1	 # tmp143,
.LVL75:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 45 view .LVU302
	movdqu	xmm0, XMMWORD PTR 25712[rcx]	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_4(D) + 25712B], MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_4(D) + 25712B]
	movq	xmm1, rdi	 # tmp143, tmp143
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 61 view .LVU303
	add	QWORD PTR 25736[rcx], 1	 # c_4(D)->freed,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 38 view .LVU304
	sal	rax, 3	 # _16,
	movq	xmm3, rax	 # _16, _16
	punpcklqdq	xmm1, xmm3	 # tmp140, _16
	.loc 1 69 42 is_stmt 1 view .LVU305
	movdqa	xmm2, xmm1	 # vect__19.131_23, tmp140
	paddq	xmm2, xmm0	 # vect__19.131_23, MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_4(D) + 25712B]
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 22 is_stmt 0 view .LVU306
	psubq	xmm0, xmm1	 # vect__17.132_8, tmp140
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:69:         c->live_bytes-=r->buffer->len*8; --c->live_buffers; ++c->freed;
	.loc 1 69 42 view .LVU307
	movsd	xmm0, xmm2	 # vect__17.132_8, vect__19.131_23
	movups	XMMWORD PTR 25712[rcx], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)c_4(D) + 25712B], vect__17.132_8
	.loc 1 69 61 is_stmt 1 view .LVU308
	.loc 1 70 9 view .LVU309
	mov	rcx, QWORD PTR [rsi]	 # _10->data, _10->data
.LVL76:
	.loc 1 70 9 is_stmt 0 view .LVU310
	call	free	 #
.LVL77:
	.loc 1 70 32 is_stmt 1 discriminator 1 view .LVU311
	mov	rcx, rsi	 #, value
.LBE226:
.LBE225:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:89: }
	.loc 1 89 1 is_stmt 0 view .LVU312
	add	rsp, 32	 #,
	.cfi_remember_state
	.cfi_def_cfa_offset 32
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 24
.LVL78:
	.loc 1 89 1 view .LVU313
	pop	rsi	 #
	.cfi_restore 4
	.cfi_def_cfa_offset 16
.LVL79:
	.loc 1 89 1 view .LVU314
	pop	rdi	 #
	.cfi_restore 5
	.cfi_def_cfa_offset 8
.LBB237:
.LBB236:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:70:         free(r->buffer->data); free(r->buffer);
	.loc 1 70 32 discriminator 1 view .LVU315
	jmp	free	 #
.LVL80:
	.p2align 4,,10
	.p2align 3
.L57:
	.cfi_restore_state
	.loc 1 70 32 discriminator 1 view .LVU316
.LBE236:
.LBE237:
	.loc 1 88 5 is_stmt 1 view .LVU317
	call	drop_ref	 #
.LVL81:
	.loc 1 88 21 discriminator 1 view .LVU318
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:88:     drop_ref(c,to); *to=value;
	.loc 1 88 24 is_stmt 0 discriminator 1 view .LVU319
	mov	QWORD PTR [rbx], rsi	 # *to_5(D), value
	mov	QWORD PTR 8[rbx], rdi	 # *to_5(D), value
.L56:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:89: }
	.loc 1 89 1 view .LVU320
	add	rsp, 32	 #,
	.cfi_def_cfa_offset 32
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 24
.LVL82:
	.loc 1 89 1 view .LVU321
	pop	rsi	 #
	.cfi_restore 4
	.cfi_def_cfa_offset 16
.LVL83:
	.loc 1 89 1 view .LVU322
	pop	rdi	 #
	.cfi_restore 5
	.cfi_def_cfa_offset 8
	.loc 1 89 1 view .LVU323
	ret	
	.cfi_endproc
.LFE7010:
	.seh_endproc
	.section .rdata,"dr"
.LC8:
	.ascii ",\0"
.LC9:
	.ascii "\0"
.LC10:
	.ascii "true\0"
.LC11:
	.ascii "false\0"
.LC12:
	.ascii "--steps\0"
.LC13:
	.ascii "--quota-bytes\0"
.LC14:
	.ascii "--fail-allocation\0"
.LC15:
	.ascii "--depth\0"
.LC16:
	.ascii "--events\0"
.LC17:
	.ascii "--output-bytes\0"
.LC18:
	.ascii "E_LIMIT_CONFIG\0"
.LC19:
	.ascii "E_DEPTH\0"
.LC33:
	.ascii "E_OVERFLOW\0"
.LC76:
	.ascii "{\"output\":[\0"
	.align 8
.LC77:
	.ascii "],\"kernel_ns\":%.0f,\"stats\":{\"steps\":%llu,\"allocation_attempts\":%zu,\"allocations\":%zu,\"live_buffers\":%zu,\"live_bytes\":%zu,\"peak_bytes\":%zu,\"freed_buffers\":%zu,\"explicit_copy_elements\":%zu},\"fault\":\0"
	.align 8
.LC78:
	.ascii "{\"code\":\"%s\",\"span\":{\"start\":%zu,\"end\":%zu},\"trace\":[\0"
.LC79:
	.ascii "]}\0"
.LC80:
	.ascii "%s{\"start\":%zu,\"end\":%zu}\0"
.LC81:
	.ascii "null\0"
	.align 8
.LC82:
	.ascii ",\"resource_events_recorded\":%s,\"resource_events\":[\0"
.LC83:
	.ascii "}\0"
.LC84:
	.ascii "release\0"
.LC85:
	.ascii "%s\"%s:%llu\0"
.LC86:
	.ascii "allocate\0"
.LC87:
	.ascii ":%zu\0"
	.section	.text.startup,"x"
	.p2align 4
	.globl	main
	.def	main;	.scl	2;	.type	32;	.endef
	.seh_proc	main
main:
.LVL84:
.LFB7032:
	.file 2 "D:/ccl/docs/evidence/s3/assembly-01/cold.c"
	.loc 2 429 32 is_stmt 1 view -0
	.cfi_startproc
	.loc 2 429 32 is_stmt 0 view .LVU325
	push	r15	 #
	.seh_pushreg	r15
	.cfi_def_cfa_offset 16
	.cfi_offset 15, -16
	mov	eax, 183224	 #,
	push	r14	 #
	.seh_pushreg	r14
	.cfi_def_cfa_offset 24
	.cfi_offset 14, -24
	push	r13	 #
	.seh_pushreg	r13
	.cfi_def_cfa_offset 32
	.cfi_offset 13, -32
	push	r12	 #
	.seh_pushreg	r12
	.cfi_def_cfa_offset 40
	.cfi_offset 12, -40
	push	rbp	 #
	.seh_pushreg	rbp
	.cfi_def_cfa_offset 48
	.cfi_offset 6, -48
	push	rdi	 #
	.seh_pushreg	rdi
	.cfi_def_cfa_offset 56
	.cfi_offset 5, -56
	push	rsi	 #
	.seh_pushreg	rsi
	.cfi_def_cfa_offset 64
	.cfi_offset 4, -64
	push	rbx	 #
	.seh_pushreg	rbx
	.cfi_def_cfa_offset 72
	.cfi_offset 3, -72
	call	___chkstk_ms
	sub	rsp, rax	 #,
	.seh_stackalloc	183224
	.cfi_def_cfa_offset 183296
	movaps	XMMWORD PTR 183072[rsp], xmm6	 #,
	.seh_savexmm	xmm6, 183072
	movaps	XMMWORD PTR 183088[rsp], xmm7	 #,
	.seh_savexmm	xmm7, 183088
	movaps	XMMWORD PTR 183104[rsp], xmm8	 #,
	.seh_savexmm	xmm8, 183104
	movaps	XMMWORD PTR 183120[rsp], xmm9	 #,
	.seh_savexmm	xmm9, 183120
	movaps	XMMWORD PTR 183136[rsp], xmm10	 #,
	.seh_savexmm	xmm10, 183136
	movaps	XMMWORD PTR 183152[rsp], xmm11	 #,
	.seh_savexmm	xmm11, 183152
	movaps	XMMWORD PTR 183168[rsp], xmm12	 #,
	.seh_savexmm	xmm12, 183168
	movaps	XMMWORD PTR 183184[rsp], xmm13	 #,
	.seh_savexmm	xmm13, 183184
	movaps	XMMWORD PTR 183200[rsp], xmm14	 #,
	.seh_savexmm	xmm14, 183200
	.cfi_offset 23, -224
	.cfi_offset 24, -208
	.cfi_offset 25, -192
	.cfi_offset 26, -176
	.cfi_offset 27, -160
	.cfi_offset 28, -144
	.cfi_offset 29, -128
	.cfi_offset 30, -112
	.cfi_offset 31, -96
	.seh_endprologue
.LBB455:
.LBB456:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:155:     Context c={0}; c.step_limit=1000000; c.quota=8000000; c.output_limit=65536; c.depth_limit=64; c.record_events=true; return c;
	.loc 1 155 13 view .LVU326
	lea	r15, 91760[rsp]	 # tmp942,
.LBE456:
.LBE455:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:429: int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
	.loc 2 429 32 view .LVU327
	mov	ebp, ecx	 # argc, tmp1000
	mov	r14, rdx	 # argv, tmp1001
	call	__main	 #
.LVL85:
	.loc 2 429 34 is_stmt 1 view .LVU328
.LBB458:
.LBI455:
	.loc 1 154 16 view .LVU329
.LBB457:
	.loc 1 155 5 view .LVU330
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:155:     Context c={0}; c.step_limit=1000000; c.quota=8000000; c.output_limit=65536; c.depth_limit=64; c.record_events=true; return c;
	.loc 1 155 13 is_stmt 0 view .LVU331
	xor	edx, edx	 #
	mov	r8d, 91304	 #,
	mov	rcx, r15	 #, tmp942
	call	memset	 #
.LVL86:
	.loc 1 155 20 is_stmt 1 view .LVU332
	.loc 1 155 42 view .LVU333
	.loc 1 155 59 view .LVU334
	.loc 1 155 81 view .LVU335
	.loc 1 155 99 view .LVU336
	.loc 1 155 121 view .LVU337
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:155:     Context c={0}; c.step_limit=1000000; c.quota=8000000; c.output_limit=65536; c.depth_limit=64; c.record_events=true; return c;
	.loc 1 155 128 is_stmt 0 view .LVU338
	lea	rdi, 448[rsp]	 # tmp944,
	mov	rdx, r15	 #, tmp942
	mov	r8d, 91304	 #,
	mov	rcx, rdi	 #, tmp944
	mov	QWORD PTR 91784[rsp], 64	 # MEM[(struct  *)_335].depth_limit,
	mov	BYTE PTR 91808[rsp], 1	 # MEM <unsigned char> [(struct  *)_335 + 48B],
	mov	QWORD PTR 117424[rsp], 1000000	 # MEM[(struct  *)_335].step_limit,
	mov	QWORD PTR 117440[rsp], 8000000	 # MEM[(struct  *)_335].quota,
	mov	QWORD PTR 117512[rsp], 65536	 # MEM[(struct  *)_335].output_limit,
	call	memcpy	 #
.LVL87:
	.loc 1 155 128 view .LVU339
.LBE457:
.LBE458:
	.loc 2 429 59 is_stmt 1 discriminator 1 view .LVU340
.LBB459:
.LBI459:
	.loc 1 157 13 view .LVU341
	.loc 1 158 5 view .LVU342
.LBB460:
	.loc 1 158 9 view .LVU343
	.loc 1 158 18 discriminator 1 view .LVU344
	cmp	ebp, 1	 # argc,
	jle	.L64	 #,
	lea	r12d, -2[rbp]	 # _550,
	add	r14, 16	 # ivtmp.375,
.LVL88:
.LBB461:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:164:         else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
	.loc 1 164 18 is_stmt 0 view .LVU345
	mov	QWORD PTR 88[rsp], rdi	 # %sfp, tmp944
.LBE461:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:158:     for(int i=1;i<argc;i+=2) {
	.loc 1 158 18 discriminator 1 view .LVU346
	mov	esi, 2	 # ivtmp.371,
	and	r12d, -2	 # _557,
.LBB462:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:164:         else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
	.loc 1 164 18 view .LVU347
	mov	rdi, r14	 # ivtmp.375, ivtmp.375
.LVL89:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:162:         if(!strcmp(argv[i],"--steps")) c->step_limit=n;
	.loc 1 162 13 view .LVU348
	lea	r13, .LC12[rip]	 # tmp996,
	add	r12d, 4	 # _556,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:164:         else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
	.loc 1 164 18 view .LVU349
	mov	r14d, r12d	 # _556, _556
.LVL90:
	.loc 1 164 18 view .LVU350
	mov	r12d, ebp	 # argc, argc
	jmp	.L72	 #
.LVL91:
	.p2align 4,,10
	.p2align 3
.L498:
	.loc 1 162 40 is_stmt 1 discriminator 1 view .LVU351
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:162:         if(!strcmp(argv[i],"--steps")) c->step_limit=n;
	.loc 1 162 53 is_stmt 0 discriminator 1 view .LVU352
	mov	QWORD PTR 26112[rsp], rbx	 # c.step_limit, n
.L67:
	.loc 1 162 53 discriminator 1 view .LVU353
.LBE462:
	.loc 1 158 25 is_stmt 1 discriminator 2 view .LVU354
.LVL92:
	.loc 1 158 18 discriminator 1 view .LVU355
	add	esi, 2	 # ivtmp.371,
.LVL93:
	.loc 1 158 18 is_stmt 0 discriminator 1 view .LVU356
	add	rdi, 16	 # ivtmp.375,
	cmp	esi, r14d	 # ivtmp.371, _556
	je	.L497	 #,
.LVL94:
.L72:
.LBB463:
	.loc 1 159 9 is_stmt 1 view .LVU357
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:159:         if(i+1==argc) return false;
	.loc 1 159 11 is_stmt 0 view .LVU358
	cmp	r12d, esi	 # argc, ivtmp.371
	je	.L65	 #,
	.loc 1 160 9 is_stmt 1 view .LVU359
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:160:         char *end=NULL; unsigned long long n=strtoull(argv[i+1],&end,10);
	.loc 1 160 46 is_stmt 0 view .LVU360
	mov	rcx, QWORD PTR [rdi]	 # MEM[(char * *)_573], MEM[(char * *)_573]
	mov	rdx, r15	 #, tmp942
	mov	r8d, 10	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:160:         char *end=NULL; unsigned long long n=strtoull(argv[i+1],&end,10);
	.loc 1 160 15 view .LVU361
	mov	QWORD PTR 91760[rsp], 0	 # MEM[(char * *)_335],
	.loc 1 160 25 is_stmt 1 view .LVU362
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:160:         char *end=NULL; unsigned long long n=strtoull(argv[i+1],&end,10);
	.loc 1 160 46 is_stmt 0 view .LVU363
	call	strtoull	 #
.LVL95:
	mov	rbx, rax	 # n, tmp1002
.LVL96:
	.loc 1 161 9 is_stmt 1 view .LVU364
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:161:         if(!*argv[i+1] || *end || argv[i+1][0]=='-') return false;
	.loc 1 161 13 is_stmt 0 view .LVU365
	mov	rax, QWORD PTR [rdi]	 # MEM[(char * *)_573], MEM[(char * *)_573]
.LVL97:
	.loc 1 161 13 view .LVU366
	movzx	eax, BYTE PTR [rax]	 # _35, *_34
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:161:         if(!*argv[i+1] || *end || argv[i+1][0]=='-') return false;
	.loc 1 161 11 view .LVU367
	test	al, al	 # _35
	je	.L65	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:161:         if(!*argv[i+1] || *end || argv[i+1][0]=='-') return false;
	.loc 1 161 32 discriminator 4 view .LVU368
	mov	rdx, QWORD PTR 91760[rsp]	 # MEM[(char * *)_335], MEM[(char * *)_335]
	cmp	BYTE PTR [rdx], 0	 # *end.0_36,
	jne	.L65	 #,
	cmp	al, 45	 # _35,
	je	.L65	 #,
	.loc 1 162 9 is_stmt 1 view .LVU369
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:162:         if(!strcmp(argv[i],"--steps")) c->step_limit=n;
	.loc 1 162 13 is_stmt 0 view .LVU370
	mov	rbp, QWORD PTR -8[rdi]	 # _40, MEM[(char * *)_573 + -8B]
	mov	rdx, r13	 #, tmp996
	mov	rcx, rbp	 #, _40
	call	strcmp	 #
.LVL98:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:162:         if(!strcmp(argv[i],"--steps")) c->step_limit=n;
	.loc 1 162 11 discriminator 1 view .LVU371
	test	eax, eax	 # tmp1003
	je	.L498	 #,
	.loc 1 163 14 is_stmt 1 view .LVU372
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:163:         else if(!strcmp(argv[i],"--quota-bytes")) c->quota=(size_t)n;
	.loc 1 163 18 is_stmt 0 view .LVU373
	lea	rdx, .LC13[rip]	 #,
	mov	rcx, rbp	 #, _40
	call	strcmp	 #
.LVL99:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:163:         else if(!strcmp(argv[i],"--quota-bytes")) c->quota=(size_t)n;
	.loc 1 163 16 discriminator 1 view .LVU374
	test	eax, eax	 # tmp1004
	jne	.L68	 #,
	.loc 1 163 51 is_stmt 1 discriminator 1 view .LVU375
.LBE463:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:158:     for(int i=1;i<argc;i+=2) {
	.loc 1 158 18 is_stmt 0 discriminator 1 view .LVU376
	add	esi, 2	 # ivtmp.371,
.LVL100:
.LBB464:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:163:         else if(!strcmp(argv[i],"--quota-bytes")) c->quota=(size_t)n;
	.loc 1 163 59 discriminator 1 view .LVU377
	mov	QWORD PTR 26128[rsp], rbx	 # c.quota, n
.LBE464:
	.loc 1 158 25 is_stmt 1 discriminator 2 view .LVU378
.LVL101:
	.loc 1 158 18 discriminator 1 view .LVU379
	add	rdi, 16	 # ivtmp.375,
	cmp	esi, r14d	 # ivtmp.371, _556
	jne	.L72	 #,
.L497:
	.loc 1 158 18 is_stmt 0 discriminator 1 view .LVU380
	mov	rdi, QWORD PTR 88[rsp]	 # tmp944, %sfp
.LVL102:
.L64:
	.loc 1 158 18 discriminator 1 view .LVU381
.LBE460:
.LBE459:
	.loc 2 430 1 is_stmt 1 view .LVU382
	xor	ecx, ecx	 #
	call	fesetround	 #
.LVL103:
	.loc 2 430 27 discriminator 1 view .LVU383
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:430: fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
	.loc 2 430 40 is_stmt 0 discriminator 1 view .LVU384
	call	now_ns	 #
.LVL104:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:431: if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
	.loc 2 431 5 view .LVU385
	mov	rax, QWORD PTR 472[rsp]	 # _2, c.depth_limit
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:430: fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
	.loc 2 430 40 discriminator 1 view .LVU386
	movapd	xmm7, xmm0	 # start, tmp1009
.LVL105:
	.loc 2 430 50 is_stmt 1 discriminator 2 view .LVU387
	.loc 2 431 1 view .LVU388
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:431: if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
	.loc 2 431 3 is_stmt 0 view .LVU389
	cmp	rax, 64	 # _2,
	jbe	.L74	 #,
	.loc 2 431 22 is_stmt 1 discriminator 1 view .LVU390
.LVL106:
.LBB471:
.LBI471:
	.loc 1 53 13 view .LVU391
.LBB472:
	.loc 1 53 50 view .LVU392
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU393
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L499	 #,
.LVL107:
.L75:
	.loc 1 53 53 view .LVU394
.LBE472:
.LBE471:
	.loc 2 432 1 is_stmt 1 view .LVU395
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:432: double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
	.loc 2 432 16 is_stmt 0 view .LVU396
	call	now_ns	 #
.LVL108:
.LBB474:
.LBB475:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:173:     printf("{\"output\":["); bool comma=false;
	.loc 1 173 5 view .LVU397
	lea	rcx, .LC76[rip]	 # tmp866,
.LBE475:
.LBE474:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:432: double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
	.loc 2 432 8 discriminator 1 view .LVU398
	movapd	xmm6, xmm0	 # tmp1121, tmp1121
.LBB494:
.LBB488:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:173:     printf("{\"output\":["); bool comma=false;
	.loc 1 173 5 view .LVU399
	call	printf	 #
.LVL109:
.LBE488:
.LBE494:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:432: double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
	.loc 2 432 8 discriminator 1 view .LVU400
	subsd	xmm6, xmm7	 # tmp1121, start
.LVL110:
	.loc 2 432 32 is_stmt 1 discriminator 1 view .LVU401
.LBB495:
.LBI474:
	.loc 1 172 13 view .LVU402
.LBB489:
	.loc 1 173 5 view .LVU403
	.loc 1 173 30 discriminator 1 view .LVU404
	.loc 1 174 5 view .LVU405
.LBB476:
	.loc 1 174 9 view .LVU406
	.loc 1 174 29 discriminator 3 view .LVU407
	cmp	QWORD PTR 26208[rsp], 0	 # c.output_len,
	je	.L202	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 16 is_stmt 0 view .LVU408
	xor	ebp, ebp	 # start
.LBE476:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:173:     printf("{\"output\":["); bool comma=false;
	.loc 1 173 35 discriminator 1 view .LVU409
	xor	eax, eax	 # comma
	lea	rdi, 26216[rsp]	 # tmp949,
.LBB477:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 24 view .LVU410
	xor	ebx, ebx	 # i
.LVL111:
.L197:
	.loc 1 174 49 is_stmt 1 discriminator 4 view .LVU411
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 is_stmt 0 discriminator 4 view .LVU412
	cmp	BYTE PTR [rdi+rbx], 10	 # MEM[(char *)&c + 25768B + i_365 * 1],
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 70 discriminator 3 view .LVU413
	lea	rsi, 1[rbx]	 # _472,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 discriminator 4 view .LVU414
	je	.L500	 #,
.LVL112:
	.loc 1 174 51 discriminator 4 view .LVU415
	mov	rbx, rsi	 # i, _472
.LVL113:
.L200:
	.loc 1 174 44 is_stmt 1 discriminator 2 view .LVU416
	.loc 1 174 29 discriminator 3 view .LVU417
	cmp	rbx, QWORD PTR 26208[rsp]	 # i, c.output_len
	jb	.L197	 #,
.LVL114:
.L202:
	.loc 1 174 29 is_stmt 0 discriminator 3 view .LVU418
.LBE477:
	.loc 1 178 5 is_stmt 1 view .LVU419
	movq	rdx, xmm6	 #, elapsed
	movapd	xmm1, xmm6	 #, elapsed
	lea	rcx, .LC77[rip]	 # tmp878,
	mov	rax, QWORD PTR 26192[rsp]	 # c.copied, c.copied
	mov	r9, QWORD PTR 26136[rsp]	 #, c.attempts
	mov	r8, QWORD PTR 26104[rsp]	 #, c.steps
	mov	QWORD PTR 72[rsp], rax	 #, c.copied
	mov	rax, QWORD PTR 26184[rsp]	 # c.freed, c.freed
	mov	QWORD PTR 64[rsp], rax	 #, c.freed
	mov	rax, QWORD PTR 26176[rsp]	 # c.peak_bytes, c.peak_bytes
	mov	QWORD PTR 56[rsp], rax	 #, c.peak_bytes
	mov	rax, QWORD PTR 26168[rsp]	 # c.live_bytes, c.live_bytes
	mov	QWORD PTR 48[rsp], rax	 #, c.live_bytes
	mov	rax, QWORD PTR 26160[rsp]	 # c.live_buffers, c.live_buffers
	mov	QWORD PTR 40[rsp], rax	 #, c.live_buffers
	mov	rax, QWORD PTR 26152[rsp]	 # c.allocations, c.allocations
	mov	QWORD PTR 32[rsp], rax	 #, c.allocations
	call	printf	 #
.LVL115:
	.loc 1 179 5 view .LVU420
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:179:     if(c->fault) {
	.loc 1 179 9 is_stmt 0 view .LVU421
	mov	rdx, QWORD PTR 448[rsp]	 # _408, c.fault
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:179:     if(c->fault) {
	.loc 1 179 7 view .LVU422
	test	rdx, rdx	 # _408
	je	.L501	 #,
	.loc 1 180 9 is_stmt 1 view .LVU423
	mov	r9, QWORD PTR 464[rsp]	 #, c.span_end
	mov	r8, QWORD PTR 456[rsp]	 #, c.span_start
	lea	rcx, .LC78[rip]	 # tmp895,
	call	printf	 #
.LVL116:
	.loc 1 181 9 view .LVU424
.LBB478:
	.loc 1 181 13 view .LVU425
	.loc 1 181 25 discriminator 6 view .LVU426
	cmp	QWORD PTR 480[rsp], 0	 # c.trace_len,
	je	.L206	 #,
	xor	esi, esi	 # i
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 44 is_stmt 0 discriminator 3 view .LVU427
	lea	rdx, .LC9[rip]	 # iftmp.15_414,
	lea	rdi, .LC80[rip]	 # tmp950,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 44 discriminator 7 view .LVU428
	mov	r9, QWORD PTR 512[rsp]	 # _370, MEM[(long long unsigned int *)&c + 64B]
	mov	r8, QWORD PTR 504[rsp]	 # _425, MEM[(long long unsigned int *)&c + 56B]
	lea	rbx, 504[rsp]	 # ivtmp.323,
	.loc 1 181 44 is_stmt 1 discriminator 7 view .LVU429
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 44 is_stmt 0 discriminator 2 view .LVU430
	lea	rbp, .LC8[rip]	 # iftmp.15_414,
	jmp	.L207	 #
.LVL117:
	.p2align 4,,10
	.p2align 3
.L502:
	.loc 1 181 44 is_stmt 1 discriminator 7 view .LVU431
	mov	r9, QWORD PTR 8[rbx]	 # _370, MEM[(long long unsigned int *)_1032 + 8B]
	mov	r8, QWORD PTR [rbx]	 # _425, MEM[(long long unsigned int *)_1032]
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 44 is_stmt 0 discriminator 2 view .LVU432
	mov	rdx, rbp	 # iftmp.15_414, iftmp.15_414
.LVL118:
.L207:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 44 discriminator 5 view .LVU433
	mov	rcx, rdi	 #, tmp950
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 39 discriminator 1 view .LVU434
	add	rsi, 1	 # i,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 25 discriminator 6 view .LVU435
	add	rbx, 16	 # ivtmp.323,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:181:         for(size_t i=0;i<c->trace_len;++i) printf("%s{\"start\":%zu,\"end\":%zu}",i?",":"",c->trace[i].start,c->trace[i].end);
	.loc 1 181 44 discriminator 5 view .LVU436
	call	printf	 #
.LVL119:
	.loc 1 181 39 is_stmt 1 discriminator 1 view .LVU437
	.loc 1 181 25 discriminator 6 view .LVU438
	cmp	rsi, QWORD PTR 480[rsp]	 # i, c.trace_len
	jb	.L502	 #,
.LVL120:
.L206:
	.loc 1 181 25 is_stmt 0 discriminator 6 view .LVU439
.LBE478:
	.loc 1 182 9 is_stmt 1 view .LVU440
	lea	rcx, .LC79[rip]	 # tmp896,
	call	printf	 #
.LVL121:
.L205:
	.loc 1 185 5 view .LVU441
	cmp	BYTE PTR 496[rsp], 0	 # c.record_events,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:185:     printf(",\"resource_events_recorded\":%s,\"resource_events\":[",c->record_events?"true":"false");
	.loc 1 185 5 is_stmt 0 discriminator 2 view .LVU442
	lea	rdx, .LC11[rip]	 # iftmp.16_418,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:185:     printf(",\"resource_events_recorded\":%s,\"resource_events\":[",c->record_events?"true":"false");
	.loc 1 185 5 view .LVU443
	je	.L208	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:185:     printf(",\"resource_events_recorded\":%s,\"resource_events\":[",c->record_events?"true":"false");
	.loc 1 185 5 discriminator 1 view .LVU444
	lea	rdx, .LC10[rip]	 # iftmp.16_418,
.L208:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:185:     printf(",\"resource_events_recorded\":%s,\"resource_events\":[",c->record_events?"true":"false");
	.loc 1 185 5 discriminator 4 view .LVU445
	lea	rcx, .LC82[rip]	 # tmp902,
	call	printf	 #
.LVL122:
	.loc 1 186 5 is_stmt 1 view .LVU446
.LBB479:
	.loc 1 186 9 view .LVU447
	.loc 1 186 21 discriminator 1 view .LVU448
	cmp	QWORD PTR 488[rsp], 0	 # c.event_len,
	je	.L215	 #,
.LBB480:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:188:         printf("%s\"%s:%" PRIu64,i?",":"",e.allocation?"allocate":"release",e.id);
	.loc 1 188 9 is_stmt 0 view .LVU449
	cmp	BYTE PTR 1528[rsp], 0	 # MEM <unsigned char> [(struct  *)&c + 1080B],
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:187:         ResourceEvent e=c->events[i];
	.loc 1 187 23 view .LVU450
	mov	r9, QWORD PTR 1536[rsp]	 # e$id, MEM[(long long unsigned int *)&c + 1088B]
	lea	rbx, 1528[rsp]	 # ivtmp.317,
	.loc 1 187 9 is_stmt 1 view .LVU451
.LVL123:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:187:         ResourceEvent e=c->events[i];
	.loc 1 187 23 is_stmt 0 view .LVU452
	mov	rbp, QWORD PTR 1544[rsp]	 # e$bytes, MEM[(long long unsigned int *)&c + 1096B]
.LVL124:
	.loc 1 188 9 is_stmt 1 view .LVU453
	je	.L503	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:188:         printf("%s\"%s:%" PRIu64,i?",":"",e.allocation?"allocate":"release",e.id);
	.loc 1 188 9 is_stmt 0 discriminator 8 view .LVU454
	lea	rdi, .LC85[rip]	 # tmp951,
	lea	rdx, .LC9[rip]	 # tmp916,
	xor	esi, esi	 # i
	mov	rcx, rdi	 #, tmp951
	lea	r8, .LC86[rip]	 #,
	call	printf	 #
.LVL125:
	.loc 1 189 9 is_stmt 1 view .LVU455
	.loc 1 189 26 discriminator 1 view .LVU456
	mov	rdx, rbp	 #, e$bytes
	lea	rcx, .LC87[rip]	 # tmp918,
	call	printf	 #
.LVL126:
.L212:
	.loc 1 190 9 view .LVU457
	mov	ecx, 34	 #,
.LBE480:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:186:     for(size_t i=0;i<c->event_len;++i) {
	.loc 1 186 35 is_stmt 0 discriminator 2 view .LVU458
	add	rsi, 1	 # i,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:186:     for(size_t i=0;i<c->event_len;++i) {
	.loc 1 186 21 discriminator 1 view .LVU459
	add	rbx, 24	 # ivtmp.317,
.LBB481:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:190:         putchar('"');
	.loc 1 190 9 view .LVU460
	call	putchar	 #
.LVL127:
.LBE481:
	.loc 1 186 35 is_stmt 1 discriminator 2 view .LVU461
	.loc 1 186 21 discriminator 1 view .LVU462
	cmp	rsi, QWORD PTR 488[rsp]	 # i, c.event_len
	jnb	.L215	 #,
.LBB482:
	.loc 1 187 9 view .LVU463
.LVL128:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:188:         printf("%s\"%s:%" PRIu64,i?",":"",e.allocation?"allocate":"release",e.id);
	.loc 1 188 9 is_stmt 0 view .LVU464
	cmp	BYTE PTR [rbx], 0	 # MEM <unsigned char> [(struct  *)_976],
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:187:         ResourceEvent e=c->events[i];
	.loc 1 187 23 view .LVU465
	mov	r9, QWORD PTR 8[rbx]	 # e$id, MEM[(long long unsigned int *)_976 + 8B]
.LVL129:
	.loc 1 188 9 is_stmt 1 view .LVU466
	je	.L504	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:187:         ResourceEvent e=c->events[i];
	.loc 1 187 23 is_stmt 0 view .LVU467
	mov	rbp, QWORD PTR 16[rbx]	 # e$bytes, MEM[(long long unsigned int *)_976 + 16B]
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:188:         printf("%s\"%s:%" PRIu64,i?",":"",e.allocation?"allocate":"release",e.id);
	.loc 1 188 9 discriminator 8 view .LVU468
	mov	rcx, rdi	 #, tmp951
	lea	r8, .LC86[rip]	 #,
	lea	rdx, .LC8[rip]	 # tmp914,
	call	printf	 #
.LVL130:
	.loc 1 189 9 is_stmt 1 view .LVU469
	.loc 1 189 26 discriminator 1 view .LVU470
	lea	rcx, .LC87[rip]	 # tmp918,
	mov	rdx, rbp	 #, e$bytes
	call	printf	 #
.LVL131:
	jmp	.L212	 #
.LVL132:
	.p2align 4,,10
	.p2align 3
.L68:
	.loc 1 189 26 is_stmt 0 discriminator 1 view .LVU471
.LBE482:
.LBE479:
.LBE489:
.LBE495:
.LBB496:
.LBB468:
.LBB465:
	.loc 1 164 14 is_stmt 1 view .LVU472
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:164:         else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
	.loc 1 164 18 is_stmt 0 view .LVU473
	lea	rdx, .LC14[rip]	 #,
	mov	rcx, rbp	 #, _40
	call	strcmp	 #
.LVL133:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:164:         else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
	.loc 1 164 16 discriminator 1 view .LVU474
	test	eax, eax	 # tmp1005
	jne	.L69	 #,
	.loc 1 164 55 is_stmt 1 discriminator 1 view .LVU475
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:164:         else if(!strcmp(argv[i],"--fail-allocation")) c->fail_allocation=(size_t)n;
	.loc 1 164 73 is_stmt 0 discriminator 1 view .LVU476
	mov	QWORD PTR 26144[rsp], rbx	 # c.fail_allocation, n
	jmp	.L67	 #
	.p2align 4,,10
	.p2align 3
.L69:
	.loc 1 165 14 is_stmt 1 view .LVU477
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:165:         else if(!strcmp(argv[i],"--depth")) c->depth_limit=(size_t)n;
	.loc 1 165 18 is_stmt 0 view .LVU478
	lea	rdx, .LC15[rip]	 # tmp545,
	mov	rcx, rbp	 #, _40
	call	strcmp	 #
.LVL134:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:165:         else if(!strcmp(argv[i],"--depth")) c->depth_limit=(size_t)n;
	.loc 1 165 16 discriminator 1 view .LVU479
	test	eax, eax	 # tmp1006
	jne	.L70	 #,
	.loc 1 165 45 is_stmt 1 discriminator 1 view .LVU480
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:165:         else if(!strcmp(argv[i],"--depth")) c->depth_limit=(size_t)n;
	.loc 1 165 59 is_stmt 0 discriminator 1 view .LVU481
	mov	QWORD PTR 472[rsp], rbx	 # c.depth_limit, n
	jmp	.L67	 #
.LVL135:
	.p2align 4,,10
	.p2align 3
.L65:
	.loc 1 165 59 discriminator 1 view .LVU482
.LBE465:
.LBE468:
.LBE496:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:429: int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
	.loc 2 429 93 discriminator 1 view .LVU483
	mov	eax, 2	 # <retval>,
.LVL136:
.L63:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:432: double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
	.loc 2 432 81 view .LVU484
	movaps	xmm6, XMMWORD PTR 183072[rsp]	 #,
	movaps	xmm7, XMMWORD PTR 183088[rsp]	 #,
	movaps	xmm8, XMMWORD PTR 183104[rsp]	 #,
	movaps	xmm9, XMMWORD PTR 183120[rsp]	 #,
	movaps	xmm10, XMMWORD PTR 183136[rsp]	 #,
	movaps	xmm11, XMMWORD PTR 183152[rsp]	 #,
	movaps	xmm12, XMMWORD PTR 183168[rsp]	 #,
	movaps	xmm13, XMMWORD PTR 183184[rsp]	 #,
	movaps	xmm14, XMMWORD PTR 183200[rsp]	 #,
	add	rsp, 183224	 #,
	.cfi_remember_state
	.cfi_restore 31
	.cfi_restore 30
	.cfi_restore 29
	.cfi_restore 28
	.cfi_restore 27
	.cfi_restore 26
	.cfi_restore 25
	.cfi_restore 24
	.cfi_restore 23
	.cfi_def_cfa_offset 72
	pop	rbx	 #
	.cfi_restore 3
	.cfi_def_cfa_offset 64
	pop	rsi	 #
	.cfi_restore 4
	.cfi_def_cfa_offset 56
	pop	rdi	 #
	.cfi_restore 5
	.cfi_def_cfa_offset 48
	pop	rbp	 #
	.cfi_restore 6
	.cfi_def_cfa_offset 40
	pop	r12	 #
	.cfi_restore 12
	.cfi_def_cfa_offset 32
	pop	r13	 #
	.cfi_restore 13
	.cfi_def_cfa_offset 24
	pop	r14	 #
	.cfi_restore 14
	.cfi_def_cfa_offset 16
	pop	r15	 #
	.cfi_restore 15
	.cfi_def_cfa_offset 8
	ret	
.LVL137:
.L70:
	.cfi_restore_state
.LBB497:
.LBB469:
.LBB466:
	.loc 1 166 14 is_stmt 1 view .LVU485
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:166:         else if(!strcmp(argv[i],"--events") && n<=1) c->record_events=n!=0;
	.loc 1 166 18 is_stmt 0 view .LVU486
	lea	rdx, .LC16[rip]	 # tmp547,
	mov	rcx, rbp	 #, _40
	call	strcmp	 #
.LVL138:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:166:         else if(!strcmp(argv[i],"--events") && n<=1) c->record_events=n!=0;
	.loc 1 166 45 discriminator 1 view .LVU487
	cmp	rbx, 1	 # n,
	ja	.L71	 #,
	test	eax, eax	 # _45
	je	.L505	 #,
.L71:
	.loc 1 167 14 is_stmt 1 view .LVU488
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:167:         else if(!strcmp(argv[i],"--output-bytes") && n<=65536) c->output_limit=(size_t)n;
	.loc 1 167 18 is_stmt 0 view .LVU489
	lea	rdx, .LC17[rip]	 # tmp553,
	mov	rcx, rbp	 #, _40
	call	strcmp	 #
.LVL139:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:167:         else if(!strcmp(argv[i],"--output-bytes") && n<=65536) c->output_limit=(size_t)n;
	.loc 1 167 51 discriminator 1 view .LVU490
	test	eax, eax	 # tmp1008
	jne	.L65	 #,
	cmp	rbx, 65536	 # n,
	ja	.L65	 #,
	.loc 1 167 64 is_stmt 1 discriminator 2 view .LVU491
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:167:         else if(!strcmp(argv[i],"--output-bytes") && n<=65536) c->output_limit=(size_t)n;
	.loc 1 167 79 is_stmt 0 discriminator 2 view .LVU492
	mov	QWORD PTR 26200[rsp], rbx	 # c.output_limit, n
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:167:         else if(!strcmp(argv[i],"--output-bytes") && n<=65536) c->output_limit=(size_t)n;
	.loc 1 167 79 view .LVU493
	jmp	.L67	 #
.LVL140:
.L74:
	.loc 1 167 79 view .LVU494
	lea	rsi, 400[rsp]	 # tmp943,
.LBE466:
.LBE469:
.LBE497:
.LBB498:
.LBB499:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:7:     Ref r2 = {NULL,false};
	.loc 2 7 9 view .LVU495
	xor	ebp, ebp	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:8:     Ref r3 = {NULL,false};
	.loc 2 8 9 view .LVU496
	xor	r12d, r12d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:9:     Ref r4 = {NULL,false};
	.loc 2 9 9 view .LVU497
	xor	r13d, r13d	 #
	movq	xmm8, rsi	 # tmp943, tmp943
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:11:     Ref r6 = {NULL,false};
	.loc 2 11 9 view .LVU498
	xor	r14d, r14d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:15:     Ref r10 = {NULL,false};
	.loc 2 15 9 view .LVU499
	xor	edx, edx	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:22:     Ref r17 = {NULL,false};
	.loc 2 22 9 view .LVU500
	xor	ecx, ecx	 #
	lea	rsi, 384[rsp]	 # tmp941,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:31:     Ref r26 = {NULL,false};
	.loc 2 31 9 view .LVU501
	xor	r8d, r8d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:34:     Ref r29 = {NULL,false};
	.loc 2 34 9 view .LVU502
	xor	r9d, r9d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:62:     Ref r57 = {NULL,false};
	.loc 2 62 9 view .LVU503
	xor	ebx, ebx	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:7:     Ref r2 = {NULL,false};
	.loc 2 7 9 view .LVU504
	mov	QWORD PTR 192[rsp], rbp	 # r2.buffer,
	movq	xmm6, rsi	 # tmp941, tmp941
.LBE499:
.LBE498:
	.loc 2 431 54 is_stmt 1 discriminator 2 view .LVU505
.LVL141:
.LBB657:
.LBI498:
	.loc 2 4 13 view .LVU506
.LBB653:
	.loc 2 5 5 view .LVU507
	.loc 2 6 5 view .LVU508
	.loc 2 7 5 view .LVU509
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:38:     Ref r33 = {NULL,false};
	.loc 2 38 9 is_stmt 0 view .LVU510
	xor	r10d, r10d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:46:     Ref r41 = {NULL,false};
	.loc 2 46 9 view .LVU511
	xor	r11d, r11d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:8:     Ref r3 = {NULL,false};
	.loc 2 8 9 view .LVU512
	mov	QWORD PTR 208[rsp], r12	 # r3.buffer,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:73:     Ref s0 = {NULL,false};
	.loc 2 73 9 view .LVU513
	xor	esi, esi	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:74:     Ref s1 = {NULL,false};
	.loc 2 74 9 view .LVU514
	xor	ebp, ebp	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:77:     Ref s4 = {NULL,false};
	.loc 2 77 9 view .LVU515
	xor	r12d, r12d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:7:     Ref r2 = {NULL,false};
	.loc 2 7 9 view .LVU516
	mov	BYTE PTR 200[rsp], 0	 # r2.owns,
	.loc 2 8 5 is_stmt 1 view .LVU517
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:8:     Ref r3 = {NULL,false};
	.loc 2 8 9 is_stmt 0 view .LVU518
	mov	BYTE PTR 216[rsp], 0	 # r3.owns,
	.loc 2 9 5 is_stmt 1 view .LVU519
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:9:     Ref r4 = {NULL,false};
	.loc 2 9 9 is_stmt 0 view .LVU520
	mov	QWORD PTR 224[rsp], r13	 # r4.buffer,
	mov	BYTE PTR 232[rsp], 0	 # r4.owns,
	.loc 2 10 5 is_stmt 1 view .LVU521
.LVL142:
	.loc 2 11 5 view .LVU522
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:11:     Ref r6 = {NULL,false};
	.loc 2 11 9 is_stmt 0 view .LVU523
	mov	QWORD PTR 240[rsp], r14	 # r6.buffer,
	mov	BYTE PTR 248[rsp], 0	 # r6.owns,
	.loc 2 12 5 is_stmt 1 view .LVU524
.LVL143:
	.loc 2 13 5 view .LVU525
	.loc 2 14 5 view .LVU526
	.loc 2 15 5 view .LVU527
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:15:     Ref r10 = {NULL,false};
	.loc 2 15 9 is_stmt 0 view .LVU528
	mov	QWORD PTR 256[rsp], rdx	 # r10.buffer,
	mov	BYTE PTR 264[rsp], 0	 # r10.owns,
	.loc 2 16 5 is_stmt 1 view .LVU529
.LVL144:
	.loc 2 17 5 view .LVU530
	.loc 2 18 5 view .LVU531
	.loc 2 19 5 view .LVU532
	.loc 2 20 5 view .LVU533
	.loc 2 21 5 view .LVU534
	.loc 2 22 5 view .LVU535
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:22:     Ref r17 = {NULL,false};
	.loc 2 22 9 is_stmt 0 view .LVU536
	mov	QWORD PTR 272[rsp], rcx	 # r17.buffer,
	mov	BYTE PTR 280[rsp], 0	 # r17.owns,
	.loc 2 23 5 is_stmt 1 view .LVU537
.LVL145:
	.loc 2 24 5 view .LVU538
	.loc 2 25 5 view .LVU539
	.loc 2 26 5 view .LVU540
	.loc 2 27 5 view .LVU541
	.loc 2 28 5 view .LVU542
	.loc 2 29 5 view .LVU543
	.loc 2 30 5 view .LVU544
	.loc 2 31 5 view .LVU545
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:31:     Ref r26 = {NULL,false};
	.loc 2 31 9 is_stmt 0 view .LVU546
	mov	QWORD PTR 288[rsp], r8	 # r26.buffer,
	mov	BYTE PTR 296[rsp], 0	 # r26.owns,
	.loc 2 32 5 is_stmt 1 view .LVU547
.LVL146:
	.loc 2 33 5 view .LVU548
	.loc 2 34 5 view .LVU549
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:34:     Ref r29 = {NULL,false};
	.loc 2 34 9 is_stmt 0 view .LVU550
	mov	QWORD PTR 304[rsp], r9	 # r29.buffer,
	mov	BYTE PTR 312[rsp], 0	 # r29.owns,
	.loc 2 35 5 is_stmt 1 view .LVU551
.LVL147:
	.loc 2 36 5 view .LVU552
	.loc 2 37 5 view .LVU553
	.loc 2 38 5 view .LVU554
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:38:     Ref r33 = {NULL,false};
	.loc 2 38 9 is_stmt 0 view .LVU555
	mov	QWORD PTR 320[rsp], r10	 # r33.buffer,
	mov	BYTE PTR 328[rsp], 0	 # r33.owns,
	.loc 2 39 5 is_stmt 1 view .LVU556
.LVL148:
	.loc 2 40 5 view .LVU557
	.loc 2 41 5 view .LVU558
	.loc 2 42 5 view .LVU559
	.loc 2 43 5 view .LVU560
	.loc 2 44 5 view .LVU561
	.loc 2 45 5 view .LVU562
	.loc 2 46 5 view .LVU563
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:46:     Ref r41 = {NULL,false};
	.loc 2 46 9 is_stmt 0 view .LVU564
	mov	QWORD PTR 336[rsp], r11	 # r41.buffer,
	mov	BYTE PTR 344[rsp], 0	 # r41.owns,
	.loc 2 47 5 is_stmt 1 view .LVU565
.LVL149:
	.loc 2 48 5 view .LVU566
	.loc 2 49 5 view .LVU567
	.loc 2 50 5 view .LVU568
	.loc 2 51 5 view .LVU569
	.loc 2 52 5 view .LVU570
	.loc 2 53 5 view .LVU571
	.loc 2 54 5 view .LVU572
	.loc 2 55 5 view .LVU573
	.loc 2 56 5 view .LVU574
	.loc 2 57 5 view .LVU575
	.loc 2 58 5 view .LVU576
	.loc 2 59 5 view .LVU577
	.loc 2 60 5 view .LVU578
	.loc 2 61 5 view .LVU579
	.loc 2 62 5 view .LVU580
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:62:     Ref r57 = {NULL,false};
	.loc 2 62 9 is_stmt 0 view .LVU581
	mov	QWORD PTR 352[rsp], rbx	 # r57.buffer,
	mov	BYTE PTR 360[rsp], 0	 # r57.owns,
	.loc 2 63 5 is_stmt 1 view .LVU582
.LVL150:
	.loc 2 64 5 view .LVU583
	.loc 2 65 5 view .LVU584
	.loc 2 66 5 view .LVU585
	.loc 2 67 5 view .LVU586
	.loc 2 68 5 view .LVU587
	.loc 2 69 5 view .LVU588
	.loc 2 70 5 view .LVU589
	.loc 2 71 5 view .LVU590
	.loc 2 72 5 view .LVU591
	.loc 2 73 5 view .LVU592
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:73:     Ref s0 = {NULL,false};
	.loc 2 73 9 is_stmt 0 view .LVU593
	mov	QWORD PTR 368[rsp], rsi	 # s0.buffer,
	mov	BYTE PTR 376[rsp], 0	 # s0.owns,
	.loc 2 74 5 is_stmt 1 view .LVU594
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:74:     Ref s1 = {NULL,false};
	.loc 2 74 9 is_stmt 0 view .LVU595
	mov	QWORD PTR 384[rsp], rbp	 # s1.buffer,
	mov	BYTE PTR 392[rsp], 0	 # s1.owns,
	.loc 2 75 5 is_stmt 1 view .LVU596
.LVL151:
	.loc 2 76 5 view .LVU597
	.loc 2 77 5 view .LVU598
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:77:     Ref s4 = {NULL,false};
	.loc 2 77 9 is_stmt 0 view .LVU599
	mov	QWORD PTR 400[rsp], r12	 # s4.buffer,
	mov	BYTE PTR 408[rsp], 0	 # s4.owns,
	.loc 2 78 5 is_stmt 1 view .LVU600
.LVL152:
	.loc 2 79 5 view .LVU601
	.loc 2 80 5 view .LVU602
	.loc 2 81 5 view .LVU603
	.loc 2 82 5 view .LVU604
	.loc 2 83 5 view .LVU605
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:83:     if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
	.loc 2 83 7 is_stmt 0 view .LVU606
	test	rax, rax	 # _2
	jne	.L76	 #,
	.loc 2 83 33 is_stmt 1 discriminator 1 view .LVU607
	.loc 2 83 59 view .LVU608
.LBB500:
.LBB501:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU609
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
.LBE501:
.LBE500:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:83:     if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
	.loc 2 83 46 discriminator 1 view .LVU610
	pxor	xmm0, xmm0	 # tmp559
.LVL153:
	.loc 2 83 46 discriminator 1 view .LVU611
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp559
	.loc 2 83 81 is_stmt 1 view .LVU612
.LVL154:
.LBB504:
.LBI500:
	.loc 1 53 13 view .LVU613
.LBB502:
	.loc 1 53 50 view .LVU614
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU615
	je	.L385	 #,
	lea	rax, 368[rsp]	 # _1131,
	lea	rbp, 192[rsp]	 # _1147,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
.LVL155:
.L78:
	.loc 1 53 53 view .LVU616
.LBE502:
.LBE504:
	.loc 2 425 10 is_stmt 1 view .LVU617
	.loc 2 426 5 view .LVU618
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:426:     clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
	.loc 2 426 26 is_stmt 0 view .LVU619
	movq	xmm2, r14	 # _1146, _1146
	movq	xmm0, rbp	 # _1148, _1147
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:426:     clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
	.loc 2 426 5 view .LVU620
	mov	rdx, r15	 #, tmp942
	mov	r8d, 14	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:426:     clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
	.loc 2 426 26 view .LVU621
	punpcklqdq	xmm0, xmm2	 # _1148, _1146
	movq	xmm3, r13	 # _1143, _1143
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:426:     clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
	.loc 2 426 5 view .LVU622
	mov	rcx, rdi	 #, tmp944
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:426:     clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
	.loc 2 426 26 view .LVU623
	movaps	XMMWORD PTR 91760[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335], _1148
	movq	xmm0, rsi	 # _1145, _1144
	movq	xmm4, r12	 # _1140, _1140
	lea	rax, 288[rsp]	 # _1138,
	punpcklqdq	xmm0, xmm3	 # _1145, _1143
	punpcklqdq	xmm6, xmm8	 # _1130, tmp943
	movaps	XMMWORD PTR 91776[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335 + 16B], _1145
	movq	xmm0, rbx	 # _1142, _1141
	punpcklqdq	xmm0, xmm4	 # _1142, _1140
	movaps	XMMWORD PTR 91856[rsp], xmm6	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335 + 96B], _1130
	movaps	XMMWORD PTR 91792[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335 + 32B], _1142
	movq	xmm0, rax	 # _1138, _1138
	lea	rax, 304[rsp]	 # _1137,
	movq	xmm5, rax	 # _1137, _1137
	lea	rax, 320[rsp]	 # _1135,
	punpcklqdq	xmm0, xmm5	 # _1139, _1137
	movaps	XMMWORD PTR 91808[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335 + 48B], _1139
	movq	xmm0, rax	 # _1135, _1135
	lea	rax, 336[rsp]	 # _1134,
	movq	xmm2, rax	 # _1134, _1134
	lea	rax, 352[rsp]	 # _1132,
	punpcklqdq	xmm0, xmm2	 # _1136, _1134
	movaps	XMMWORD PTR 91824[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335 + 64B], _1136
	movq	xmm0, rax	 # _1132, _1132
	movhps	xmm0, QWORD PTR 120[rsp]	 # _1133, %sfp
	movaps	XMMWORD PTR 91840[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)_335 + 80B], _1133
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:426:     clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
	.loc 2 426 5 view .LVU624
	call	clear_refs	 #
.LVL156:
	.loc 2 427 5 is_stmt 1 view .LVU625
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:427:     return !c->fault;
	.loc 2 427 12 is_stmt 0 view .LVU626
	jmp	.L75	 #
.LVL157:
	.p2align 4,,10
	.p2align 3
.L504:
	.loc 2 427 12 view .LVU627
.LBE653:
.LBE657:
.LBB658:
.LBB490:
.LBB484:
.LBB483:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:188:         printf("%s\"%s:%" PRIu64,i?",":"",e.allocation?"allocate":"release",e.id);
	.loc 1 188 9 discriminator 8 view .LVU628
	lea	r8, .LC84[rip]	 #,
	lea	rdx, .LC8[rip]	 # tmp910,
	mov	rcx, rdi	 #, tmp951
	call	printf	 #
.LVL158:
	.loc 1 189 9 is_stmt 1 view .LVU629
	jmp	.L212	 #
.LVL159:
	.p2align 4,,10
	.p2align 3
.L503:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:188:         printf("%s\"%s:%" PRIu64,i?",":"",e.allocation?"allocate":"release",e.id);
	.loc 1 188 9 is_stmt 0 discriminator 8 view .LVU630
	lea	rdi, .LC85[rip]	 # tmp951,
	lea	r8, .LC84[rip]	 #,
	xor	esi, esi	 # i
	lea	rdx, .LC9[rip]	 # tmp912,
	mov	rcx, rdi	 #, tmp951
	call	printf	 #
.LVL160:
	.loc 1 189 9 is_stmt 1 view .LVU631
	jmp	.L212	 #
.LVL161:
	.p2align 4,,10
	.p2align 3
.L500:
	.loc 1 189 9 is_stmt 0 view .LVU632
.LBE483:
.LBE484:
.LBB485:
	.loc 1 175 9 is_stmt 1 view .LVU633
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:175:         if(comma) putchar(','); comma=true; putchar('"');
	.loc 1 175 11 is_stmt 0 view .LVU634
	test	al, al	 # comma
	jne	.L403	 #,
	mov	r13, QWORD PTR __imp___acrt_iob_func[rip]	 # tmp948,
.LVL162:
.L201:
	.loc 1 175 33 is_stmt 1 discriminator 3 view .LVU635
	.loc 1 175 45 view .LVU636
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:175:         if(comma) putchar(','); comma=true; putchar('"');
	.loc 1 175 45 is_stmt 0 discriminator 3 view .LVU637
	mov	ecx, 34	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 9 discriminator 1 view .LVU638
	sub	rbx, rbp	 # i, start
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:175:         if(comma) putchar(','); comma=true; putchar('"');
	.loc 1 175 45 discriminator 3 view .LVU639
	call	putchar	 #
.LVL163:
	.loc 1 176 9 is_stmt 1 view .LVU640
	mov	ecx, 1	 #,
	call	r13	 # tmp948
.LVL164:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 9 is_stmt 0 discriminator 1 view .LVU641
	lea	rcx, [rdi+rbp]	 # _396,
	mov	r8, rbx	 #, i
	mov	edx, 1	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 9 view .LVU642
	mov	r9, rax	 # tmp1122,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 9 discriminator 1 view .LVU643
	call	fwrite	 #
.LVL165:
	.loc 1 176 51 is_stmt 1 discriminator 2 view .LVU644
	mov	ecx, 34	 #,
	call	putchar	 #
.LVL166:
	.loc 1 176 65 discriminator 3 view .LVU645
	.loc 1 174 44 discriminator 2 view .LVU646
	.loc 1 174 29 discriminator 3 view .LVU647
	cmp	rsi, QWORD PTR 26208[rsp]	 # _472, c.output_len
	jnb	.L202	 #,
.LVL167:
	.loc 1 174 49 discriminator 4 view .LVU648
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 is_stmt 0 discriminator 4 view .LVU649
	cmp	BYTE PTR [rdi+rsi], 10	 # MEM[(char *)&c + 25768B + _562 * 1],
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 70 discriminator 3 view .LVU650
	lea	r12, 1[rsi]	 # _263,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 discriminator 4 view .LVU651
	je	.L223	 #,
	.loc 1 174 44 is_stmt 1 discriminator 2 view .LVU652
.LVL168:
	.loc 1 174 29 discriminator 3 view .LVU653
	cmp	r12, QWORD PTR 26208[rsp]	 # _263, c.output_len
	jnb	.L202	 #,
.LVL169:
	.loc 1 174 49 discriminator 4 view .LVU654
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 is_stmt 0 discriminator 4 view .LVU655
	cmp	BYTE PTR [rdi+r12], 10	 # MEM[(char *)&c + 25768B + _972 * 1],
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 70 discriminator 3 view .LVU656
	lea	rbx, 2[rsi]	 # i,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 discriminator 4 view .LVU657
	je	.L224	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 70 discriminator 3 view .LVU658
	mov	rbp, rsi	 # start, _472
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:175:         if(comma) putchar(','); comma=true; putchar('"');
	.loc 1 175 38 discriminator 3 view .LVU659
	mov	eax, 1	 # comma,
	jmp	.L200	 #
.LVL170:
.L215:
	.loc 1 175 38 discriminator 3 view .LVU660
.LBE485:
	.loc 1 192 5 is_stmt 1 view .LVU661
	mov	ecx, 93	 #,
	call	putchar	 #
.LVL171:
	.loc 1 196 5 view .LVU662
	lea	rcx, .LC83[rip]	 # tmp903,
	call	puts	 #
.LVL172:
	.loc 1 196 5 is_stmt 0 view .LVU663
.LBE490:
.LBE658:
	.loc 2 432 57 is_stmt 1 discriminator 2 view .LVU664
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:432: double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
	.loc 2 432 76 is_stmt 0 discriminator 2 view .LVU665
	xor	eax, eax	 # <retval>
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	setne	al	 #, <retval>
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:432: double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
	.loc 2 432 76 view .LVU666
	jmp	.L63	 #
.LVL173:
.L223:
.LBB659:
.LBB491:
.LBB486:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:174:     for(size_t start=0,i=0;i<c->output_len;++i) if(c->output[i]=='\n') {
	.loc 1 174 51 discriminator 4 view .LVU667
	mov	rbx, rsi	 # i, _472
.LVL174:
.L203:
	.loc 1 175 19 is_stmt 1 discriminator 1 view .LVU668
	mov	ecx, 44	 #,
	mov	rbp, rsi	 # start, _472
	mov	rsi, r12	 # _472, _263
.LVL175:
	.loc 1 175 19 is_stmt 0 discriminator 1 view .LVU669
	call	putchar	 #
.LVL176:
	jmp	.L201	 #
.LVL177:
.L224:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:176:         fwrite(c->output+start,1,i-start,stdout); putchar('"'); start=i+1;
	.loc 1 176 70 discriminator 3 view .LVU670
	xchg	r12, rbx	 # _263, i
.LVL178:
	.loc 1 176 70 discriminator 3 view .LVU671
	jmp	.L203	 #
.LVL179:
.L76:
	.loc 1 176 70 discriminator 3 view .LVU672
.LBE486:
.LBE491:
.LBE659:
.LBB660:
.LBB654:
	.loc 2 84 5 is_stmt 1 view .LVU673
.LDL1:
	.loc 2 85 5 view .LVU674
	.loc 2 86 5 view .LVU675
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:86:     if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
	.loc 2 86 9 is_stmt 0 view .LVU676
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL180:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:86:     if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
	.loc 2 86 7 discriminator 1 view .LVU677
	test	al, al	 # tmp1010
	je	.L81	 #,
	.loc 2 87 5 is_stmt 1 view .LVU678
	.loc 2 88 5 view .LVU679
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:88:     if(c->fault) goto cleanup;
	.loc 2 88 7 is_stmt 0 view .LVU680
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L386	 #,
	lea	rax, 368[rsp]	 # _1131,
	lea	rbp, 192[rsp]	 # _1147,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.LVL181:
.L501:
	.loc 2 88 7 view .LVU681
.LBE654:
.LBE660:
.LBB661:
.LBB492:
	.loc 1 184 10 is_stmt 1 view .LVU682
	lea	rcx, .LC81[rip]	 # tmp901,
	call	printf	 #
.LVL182:
	jmp	.L205	 #
.LVL183:
.L499:
	.loc 1 184 10 is_stmt 0 view .LVU683
.LBE492:
.LBE661:
.LBB662:
.LBB473:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU684
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU685
	lea	rax, .LC18[rip]	 # tmp1226,
	mov	QWORD PTR 448[rsp], rax	 # c.fault, tmp1226
	jmp	.L75	 #
.LVL184:
.L505:
	.loc 1 53 73 discriminator 1 view .LVU686
.LBE473:
.LBE662:
.LBB663:
.LBB470:
.LBB467:
	.loc 1 166 54 is_stmt 1 discriminator 2 view .LVU687
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:166:         else if(!strcmp(argv[i],"--events") && n<=1) c->record_events=n!=0;
	.loc 1 166 9 is_stmt 0 discriminator 2 view .LVU688
	mov	BYTE PTR 496[rsp], bl	 # c.record_events, n
	and	BYTE PTR 496[rsp], 1	 # c.record_events,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:166:         else if(!strcmp(argv[i],"--events") && n<=1) c->record_events=n!=0;
	.loc 1 166 70 view .LVU689
	jmp	.L67	 #
.LVL185:
.L81:
	.loc 1 166 70 view .LVU690
.LBE467:
.LBE470:
.LBE663:
.LBB664:
.LBB655:
	.loc 2 86 20 is_stmt 1 discriminator 1 view .LVU691
	.loc 2 86 20 discriminator 1 view .LVU692
	.loc 2 86 20 discriminator 1 view .LVU693
	.loc 2 86 20 view .LVU694
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:86:     if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
	.loc 2 86 20 is_stmt 0 discriminator 1 view .LVU695
	movdqa	xmm0, XMMWORD PTR .LC20[rip]	 # tmp562,
.LVL186:
	.loc 2 86 20 discriminator 1 view .LVU696
	lea	rax, 368[rsp]	 # _1131,
	lea	rbp, 192[rsp]	 # _1147,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp562
	.loc 2 86 20 is_stmt 1 view .LVU697
	.loc 2 86 40 view .LVU698
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.LVL187:
.L385:
.LBB505:
.LBB503:
	.loc 1 53 65 discriminator 1 view .LVU699
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU700
	lea	rax, .LC19[rip]	 # tmp1230,
	lea	rbp, 192[rsp]	 # _1147,
	mov	QWORD PTR 448[rsp], rax	 # c.fault, tmp1230
	lea	rax, 368[rsp]	 # _1131,
	lea	r14, 208[rsp]	 # _1146,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.LVL188:
.L386:
	.loc 1 53 73 discriminator 1 view .LVU701
.LBE503:
.LBE505:
	.loc 2 89 5 is_stmt 1 view .LVU702
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:89:     if(!tick(c)) { MARK_SPAN(c,45,51); goto cleanup; }
	.loc 2 89 9 is_stmt 0 view .LVU703
	call	tick	 #
.LVL189:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:89:     if(!tick(c)) { MARK_SPAN(c,45,51); goto cleanup; }
	.loc 2 89 7 discriminator 1 view .LVU704
	test	al, al	 # tmp1011
	je	.L506	 #,
	.loc 2 90 5 is_stmt 1 view .LVU705
.LVL190:
	.loc 2 91 5 view .LVU706
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:91:     if(c->fault) goto cleanup;
	.loc 2 91 7 is_stmt 0 view .LVU707
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L387	 #,
	lea	rax, 368[rsp]	 # _1131,
	lea	rbp, 192[rsp]	 # _1147,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.LVL191:
.L403:
	.loc 2 91 7 view .LVU708
.LBE655:
.LBE664:
.LBB665:
.LBB493:
.LBB487:
	mov	r12, rsi	 # _263, _472
	mov	r13, QWORD PTR __imp___acrt_iob_func[rip]	 # tmp948,
	mov	rsi, rbp	 # _472, start
	jmp	.L203	 #
.LVL192:
.L506:
	.loc 2 91 7 view .LVU709
.LBE487:
.LBE493:
.LBE665:
.LBB666:
.LBB656:
	.loc 2 89 20 is_stmt 1 discriminator 1 view .LVU710
	.loc 2 89 20 discriminator 1 view .LVU711
	.loc 2 89 20 discriminator 1 view .LVU712
	.loc 2 89 20 view .LVU713
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:89:     if(!tick(c)) { MARK_SPAN(c,45,51); goto cleanup; }
	.loc 2 89 20 is_stmt 0 discriminator 1 view .LVU714
	movdqa	xmm0, XMMWORD PTR .LC21[rip]	 # tmp564,
.LVL193:
	.loc 2 89 20 discriminator 1 view .LVU715
	lea	rax, 368[rsp]	 # _1131,
	lea	rbp, 192[rsp]	 # _1147,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp564
	.loc 2 89 20 is_stmt 1 view .LVU716
	.loc 2 89 40 view .LVU717
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.LVL194:
.L387:
	.loc 2 92 5 view .LVU718
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:92:     if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
	.loc 2 92 9 is_stmt 0 view .LVU719
	call	tick	 #
.LVL195:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:92:     if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
	.loc 2 92 7 discriminator 1 view .LVU720
	test	al, al	 # tmp1012
	je	.L81	 #,
	.loc 2 93 5 is_stmt 1 view .LVU721
	.loc 2 93 5 view .LVU722
	.loc 2 93 5 view .LVU723
	.loc 2 93 5 view .LVU724
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:94:     put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
	.loc 2 94 5 is_stmt 0 discriminator 4 view .LVU725
	lea	rax, 176[rsp]	 # tmp952,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:93:     MARK_SPAN(c,42,43);
	.loc 2 93 5 view .LVU726
	movdqa	xmm0, XMMWORD PTR .LC20[rip]	 # tmp566,
.LVL196:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:94:     put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
	.loc 2 94 5 discriminator 4 view .LVU727
	mov	rdx, rdi	 #, tmp944
	mov	r8d, 100000	 #,
	mov	rsi, rax	 # tmp952, tmp952
	mov	rcx, rax	 #, tmp952
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:94:     put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
	.loc 2 94 5 discriminator 1 view .LVU728
	lea	rbp, 192[rsp]	 # _1147,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:94:     put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
	.loc 2 94 5 discriminator 4 view .LVU729
	mov	QWORD PTR 128[rsp], rax	 # %sfp, tmp952
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:93:     MARK_SPAN(c,42,43);
	.loc 2 93 5 view .LVU730
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp566
	.loc 2 93 5 is_stmt 1 view .LVU731
	.loc 2 94 5 view .LVU732
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:94:     put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
	.loc 2 94 5 is_stmt 0 discriminator 4 view .LVU733
	call	allocate_ref	 #
.LVL197:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:94:     put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
	.loc 2 94 5 discriminator 1 view .LVU734
	mov	r8, rsi	 #, tmp952
	mov	rdx, rbp	 #, _1147
	mov	rcx, rdi	 #, tmp944
	call	put_ref	 #
.LVL198:
	.loc 2 95 5 is_stmt 1 view .LVU735
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:95:     if(c->fault) goto cleanup;
	.loc 2 95 7 is_stmt 0 view .LVU736
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L388	 #,
	lea	rax, 368[rsp]	 # _1131,
	lea	r14, 208[rsp]	 # _1146,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L388:
.LBB506:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:96:     for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
	.loc 2 96 16 view .LVU737
	xor	edx, edx	 # i
	jmp	.L82	 #
.LVL199:
.L83:
	.loc 2 96 44 is_stmt 1 discriminator 5 view .LVU738
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:96:     for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
	.loc 2 96 48 is_stmt 0 discriminator 5 view .LVU739
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL200:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:96:     for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
	.loc 2 96 46 discriminator 5 view .LVU740
	test	al, al	 # tmp1013
	je	.L507	 #,
	.loc 2 96 71 is_stmt 1 discriminator 3 view .LVU741
.LVL201:
.LBB507:
.LBI507:
	.loc 1 107 16 view .LVU742
.LBB508:
	.loc 1 107 47 view .LVU743
	.loc 1 107 58 view .LVU744
	.loc 1 107 78 view .LVU745
	.loc 1 107 78 is_stmt 0 view .LVU746
.LBE508:
.LBE507:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:96:     for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
	.loc 2 96 89 discriminator 1 view .LVU747
	mov	rax, QWORD PTR [r8]	 # _59->data, _59->data
	mov	QWORD PTR [rax+rdx*8], rdx	 # *_63, i
	.loc 2 96 37 is_stmt 1 discriminator 1 view .LVU748
	add	rdx, 1	 # i,
.LVL202:
.L82:
	.loc 2 96 21 discriminator 4 view .LVU749
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:96:     for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
	.loc 2 96 24 is_stmt 0 discriminator 4 view .LVU750
	mov	r8, QWORD PTR 192[rsp]	 # _59, r2.buffer
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:96:     for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
	.loc 2 96 21 discriminator 4 view .LVU751
	cmp	rdx, QWORD PTR 8[r8]	 # i, _59->len
	jb	.L83	 #,
.LBE506:
	.loc 2 97 5 is_stmt 1 view .LVU752
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:97:     if(c->fault) goto cleanup;
	.loc 2 97 7 is_stmt 0 view .LVU753
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L390	 #,
	lea	rax, 368[rsp]	 # _1131,
	lea	r14, 208[rsp]	 # _1146,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L507:
	lea	rax, 368[rsp]	 # _1131,
	lea	r14, 208[rsp]	 # _1146,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L390:
	.loc 2 98 5 is_stmt 1 view .LVU754
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:98:     if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
	.loc 2 98 9 is_stmt 0 view .LVU755
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL203:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:98:     if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
	.loc 2 98 7 discriminator 1 view .LVU756
	test	al, al	 # tmp1014
	jne	.L84	 #,
	.loc 2 98 20 is_stmt 1 discriminator 1 view .LVU757
	.loc 2 98 20 discriminator 1 view .LVU758
	.loc 2 98 20 discriminator 1 view .LVU759
	.loc 2 98 20 view .LVU760
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:98:     if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
	.loc 2 98 20 is_stmt 0 discriminator 1 view .LVU761
	movdqa	xmm0, XMMWORD PTR .LC22[rip]	 # tmp575,
	lea	rax, 368[rsp]	 # _1131,
	lea	r14, 208[rsp]	 # _1146,
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp575
	.loc 2 98 20 is_stmt 1 view .LVU762
	.loc 2 98 40 view .LVU763
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L84:
	.loc 2 99 5 view .LVU764
.LVL204:
.LBB509:
.LBI509:
	.loc 1 90 12 view .LVU765
.LBB510:
	.loc 1 90 34 view .LVU766
	.loc 1 90 54 view .LVU767
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 58 is_stmt 0 view .LVU768
	movzx	ecx, BYTE PTR 200[rsp]	 # r$8, MEM <unsigned char> [(struct Ref *)&r2 + 8B]
.LVL205:
	.loc 1 90 67 is_stmt 1 view .LVU769
.LBE510:
.LBE509:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:99:     put_ref(c,&s0,move_ref(&r2));
	.loc 2 99 5 is_stmt 0 discriminator 1 view .LVU770
	lea	rax, 368[rsp]	 # _1131,
.LBB514:
.LBB511:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 79 view .LVU771
	xor	esi, esi	 #
.LBE511:
.LBE514:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:99:     put_ref(c,&s0,move_ref(&r2));
	.loc 2 99 5 discriminator 1 view .LVU772
	mov	QWORD PTR 176[rsp], r8	 #, D.101739
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LVL206:
	.loc 2 99 5 discriminator 1 view .LVU773
	mov	rdx, rax	 #, _1131
.LVL207:
.LBB515:
.LBB512:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 79 view .LVU774
	mov	QWORD PTR 192[rsp], rsi	 # r2.buffer,
	.loc 1 90 86 is_stmt 1 view .LVU775
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 111 is_stmt 0 view .LVU776
	movzx	r9d, cl	 # D.101739, r$8
.LBE512:
.LBE515:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:99:     put_ref(c,&s0,move_ref(&r2));
	.loc 2 99 5 discriminator 1 view .LVU777
	mov	rcx, rdi	 #, tmp944
.LVL208:
	.loc 2 99 5 discriminator 1 view .LVU778
	mov	QWORD PTR 120[rsp], rax	 # %sfp, _1131
.LBB516:
.LBB513:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 96 view .LVU779
	mov	BYTE PTR 200[rsp], 0	 # r2.owns,
.LVL209:
	.loc 1 90 104 is_stmt 1 view .LVU780
	.loc 1 90 104 is_stmt 0 view .LVU781
.LBE513:
.LBE516:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:99:     put_ref(c,&s0,move_ref(&r2));
	.loc 2 99 5 discriminator 1 view .LVU782
	mov	QWORD PTR 184[rsp], r9	 #, D.101739
	call	put_ref	 #
.LVL210:
	.loc 2 100 5 is_stmt 1 view .LVU783
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:100:     if(c->fault) goto cleanup;
	.loc 2 100 7 is_stmt 0 view .LVU784
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L391	 #,
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L391:
	.loc 2 101 5 is_stmt 1 view .LVU785
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:101:     if(!tick(c)) { MARK_SPAN(c,75,79); goto cleanup; }
	.loc 2 101 9 is_stmt 0 view .LVU786
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL211:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:101:     if(!tick(c)) { MARK_SPAN(c,75,79); goto cleanup; }
	.loc 2 101 7 discriminator 1 view .LVU787
	test	al, al	 # tmp1015
	jne	.L85	 #,
	.loc 2 101 20 is_stmt 1 discriminator 1 view .LVU788
	.loc 2 101 20 discriminator 1 view .LVU789
	.loc 2 101 20 discriminator 1 view .LVU790
	.loc 2 101 20 view .LVU791
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:101:     if(!tick(c)) { MARK_SPAN(c,75,79); goto cleanup; }
	.loc 2 101 20 is_stmt 0 discriminator 1 view .LVU792
	movdqa	xmm0, XMMWORD PTR .LC23[rip]	 # tmp580,
	lea	r14, 208[rsp]	 # _1146,
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp580
	.loc 2 101 20 is_stmt 1 view .LVU793
	.loc 2 101 40 view .LVU794
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L85:
	.loc 2 102 5 view .LVU795
.LVL212:
.LBB517:
.LBI517:
	.loc 1 91 12 view .LVU796
.LBB518:
	.loc 1 91 35 view .LVU797
	.loc 1 91 57 view .LVU798
	.loc 1 91 74 view .LVU799
	.loc 1 91 74 is_stmt 0 view .LVU800
.LBE518:
.LBE517:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:102:     put_ref(c,&r3,borrow_ref(s0));
	.loc 2 102 5 discriminator 1 view .LVU801
	mov	rax, QWORD PTR 368[rsp]	 # D.101738, s0.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
	lea	r14, 208[rsp]	 # _1146,
	xor	ebx, ebx	 #
	mov	rdx, r14	 #, _1146
	mov	QWORD PTR 184[rsp], rbx	 #,
	mov	QWORD PTR 176[rsp], rax	 #, D.101738
	call	put_ref	 #
.LVL213:
	.loc 2 103 5 is_stmt 1 view .LVU802
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:103:     if(c->fault) goto cleanup;
	.loc 2 103 7 is_stmt 0 view .LVU803
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L392	 #,
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L392:
	.loc 2 104 5 is_stmt 1 view .LVU804
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:104:     if(!tick(c)) { MARK_SPAN(c,69,74); goto cleanup; }
	.loc 2 104 9 is_stmt 0 view .LVU805
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL214:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:104:     if(!tick(c)) { MARK_SPAN(c,69,74); goto cleanup; }
	.loc 2 104 20 discriminator 1 view .LVU806
	movdqa	xmm0, XMMWORD PTR .LC24[rip]	 # tmp585,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp585
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:104:     if(!tick(c)) { MARK_SPAN(c,69,74); goto cleanup; }
	.loc 2 104 7 discriminator 1 view .LVU807
	test	al, al	 # tmp1016
	jne	.L86	 #,
	.loc 2 104 20 is_stmt 1 discriminator 1 view .LVU808
	.loc 2 104 20 discriminator 1 view .LVU809
	.loc 2 104 20 discriminator 1 view .LVU810
	.loc 2 104 20 view .LVU811
	.loc 2 104 20 view .LVU812
	.loc 2 104 40 view .LVU813
	lea	rsi, 224[rsp]	 # _1144,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L86:
	.loc 2 105 5 view .LVU814
	.loc 2 105 5 view .LVU815
	.loc 2 105 5 view .LVU816
	.loc 2 105 5 view .LVU817
	.loc 2 105 5 view .LVU818
	.loc 2 106 5 view .LVU819
	mov	rbx, QWORD PTR 208[rsp]	 # _326, MEM[(struct Buffer * *)&r3]
.LVL215:
.LBB519:
.LBI519:
	.loc 1 128 12 view .LVU820
.LBB520:
	.loc 1 129 5 view .LVU821
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:129:     Ref r=allocate_ref(c,original.buffer->len);
	.loc 1 129 11 is_stmt 0 view .LVU822
	mov	rcx, QWORD PTR 128[rsp]	 #, %sfp
	mov	rdx, rdi	 #, tmp944
	mov	r8, QWORD PTR 8[rbx]	 #, _326->len
	call	allocate_ref	 #
.LVL216:
.LBB521:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:131:     for(size_t i=0;i<original.buffer->len;++i) {
	.loc 1 131 16 view .LVU823
	xor	eax, eax	 # i
.LBE521:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:130:     if(c->fault) return r;
	.loc 1 130 7 view .LVU824
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:129:     Ref r=allocate_ref(c,original.buffer->len);
	.loc 1 129 11 view .LVU825
	mov	rdx, QWORD PTR 176[rsp]	 # r,
.LVL217:
	.loc 1 129 11 view .LVU826
	mov	rcx, QWORD PTR 184[rsp]	 # r,
.LVL218:
	.loc 1 130 5 is_stmt 1 view .LVU827
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:130:     if(c->fault) return r;
	.loc 1 130 7 is_stmt 0 view .LVU828
	je	.L88	 #,
.L87:
	.loc 1 130 18 is_stmt 1 discriminator 1 view .LVU829
.LVL219:
	.loc 1 130 18 is_stmt 0 discriminator 1 view .LVU830
.LBE520:
.LBE519:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:106:     put_ref(c,&r4,clone_ref(c,r3));
	.loc 2 106 5 discriminator 1 view .LVU831
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
	lea	rsi, 224[rsp]	 # _1144,
	mov	QWORD PTR 176[rsp], rdx	 #, r
.LVL220:
	.loc 2 106 5 discriminator 1 view .LVU832
	mov	QWORD PTR 184[rsp], rcx	 #, r
	mov	rdx, rsi	 #, _1144
.LVL221:
	.loc 2 106 5 discriminator 1 view .LVU833
	mov	rcx, rdi	 #, tmp944
	.loc 2 106 5 discriminator 1 view .LVU834
	call	put_ref	 #
.LVL222:
	.loc 2 107 5 is_stmt 1 view .LVU835
	mov	rdx, r14	 #, _1146
	mov	rcx, rdi	 #, tmp944
	call	drop_ref	 #
.LVL223:
	.loc 2 108 5 view .LVU836
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:108:     if(c->fault) goto cleanup;
	.loc 2 108 7 is_stmt 0 view .LVU837
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L393	 #,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.LVL224:
.L90:
.LBB532:
.LBB531:
.LBB530:
.LBB522:
.LBB523:
	.loc 1 63 5 is_stmt 1 view .LVU838
	add	r8, 1	 # tmp596,
	mov	QWORD PTR 26104[rsp], r8	 # c.steps, tmp596
	.loc 1 63 17 view .LVU839
.LVL225:
	.loc 1 63 17 is_stmt 0 view .LVU840
.LBE523:
.LBE522:
	.loc 1 133 9 is_stmt 1 view .LVU841
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:133:         r.buffer->data[i]=original.buffer->data[i]; ++c->copied;
	.loc 1 133 48 is_stmt 0 view .LVU842
	mov	r8, QWORD PTR [rbx]	 # _326->data, _326->data
	mov	r9, QWORD PTR [r8+rax*8]	 # _343, *_339
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:133:         r.buffer->data[i]=original.buffer->data[i]; ++c->copied;
	.loc 1 133 26 view .LVU843
	mov	r8, QWORD PTR [rdx]	 # r$buffer_13->data, r$buffer_13->data
	mov	QWORD PTR [r8+rax*8], r9	 # *_342, _343
	.loc 1 133 53 is_stmt 1 view .LVU844
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:131:     for(size_t i=0;i<original.buffer->len;++i) {
	.loc 1 131 43 is_stmt 0 discriminator 2 view .LVU845
	add	rax, 1	 # i,
.LVL226:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:133:         r.buffer->data[i]=original.buffer->data[i]; ++c->copied;
	.loc 1 133 53 view .LVU846
	add	QWORD PTR 26192[rsp], 1	 # c.copied,
	.loc 1 134 9 is_stmt 1 view .LVU847
	.loc 1 131 43 discriminator 2 view .LVU848
.LVL227:
.L88:
	.loc 1 131 21 discriminator 1 view .LVU849
	cmp	rax, QWORD PTR 8[rbx]	 # i, _326->len
	jnb	.L87	 #,
	.loc 1 132 9 view .LVU850
.LVL228:
.LBB529:
.LBI522:
	.loc 1 60 13 view .LVU851
.LBB528:
	.loc 1 61 5 view .LVU852
	.loc 1 62 5 view .LVU853
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:62:     if (c->steps>=c->step_limit) { fail(c,"E_STEPS"); return false; }
	.loc 1 62 10 is_stmt 0 view .LVU854
	mov	r8, QWORD PTR 26104[rsp]	 # _348, c.steps
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:62:     if (c->steps>=c->step_limit) { fail(c,"E_STEPS"); return false; }
	.loc 1 62 8 view .LVU855
	cmp	r8, QWORD PTR 26112[rsp]	 # _348, c.step_limit
	jb	.L90	 #,
.LVL229:
.LBB524:
.LBI524:
	.loc 1 60 13 is_stmt 1 view .LVU856
.LBB525:
	.loc 1 62 36 discriminator 1 view .LVU857
.LBB526:
.LBI526:
	.loc 1 53 13 view .LVU858
.LBB527:
	.loc 1 53 50 view .LVU859
	.loc 1 53 65 discriminator 1 view .LVU860
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU861
	lea	rax, .LC6[rip]	 # tmp1242,
.LVL230:
	.loc 1 53 73 discriminator 1 view .LVU862
	mov	QWORD PTR 448[rsp], rax	 # c.fault, tmp1242
.LVL231:
	.loc 1 53 73 discriminator 1 view .LVU863
	jmp	.L87	 #
.LVL232:
.L393:
	.loc 1 53 73 discriminator 1 view .LVU864
.LBE527:
.LBE526:
.LBE525:
.LBE524:
.LBE528:
.LBE529:
.LBE530:
.LBE531:
.LBE532:
	.loc 2 109 5 is_stmt 1 view .LVU865
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:109:     if(!tick(c)) { MARK_SPAN(c,56,59); goto cleanup; }
	.loc 2 109 9 is_stmt 0 view .LVU866
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL233:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:109:     if(!tick(c)) { MARK_SPAN(c,56,59); goto cleanup; }
	.loc 2 109 7 discriminator 1 view .LVU867
	test	al, al	 # tmp1017
	jne	.L92	 #,
	.loc 2 109 20 is_stmt 1 discriminator 1 view .LVU868
	.loc 2 109 20 discriminator 1 view .LVU869
	.loc 2 109 20 discriminator 1 view .LVU870
	.loc 2 109 20 view .LVU871
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:109:     if(!tick(c)) { MARK_SPAN(c,56,59); goto cleanup; }
	.loc 2 109 20 is_stmt 0 discriminator 1 view .LVU872
	movdqa	xmm0, XMMWORD PTR .LC25[rip]	 # tmp600,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp600
	.loc 2 109 20 is_stmt 1 view .LVU873
	.loc 2 109 40 view .LVU874
	jmp	.L78	 #
.L92:
	.loc 2 110 5 view .LVU875
.LVL234:
.LBB533:
.LBI533:
	.loc 1 90 12 view .LVU876
.LBB534:
	.loc 1 90 34 view .LVU877
	.loc 1 90 54 view .LVU878
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 58 is_stmt 0 view .LVU879
	movzx	ecx, BYTE PTR 232[rsp]	 # r$8, MEM <unsigned char> [(struct Ref *)&r4 + 8B]
	mov	rax, QWORD PTR 224[rsp]	 # r$buffer, r4.buffer
.LVL235:
	.loc 1 90 67 is_stmt 1 view .LVU880
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 79 is_stmt 0 view .LVU881
	xor	r11d, r11d	 #
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 96 view .LVU882
	mov	BYTE PTR 232[rsp], 0	 # r4.owns,
.LBE534:
.LBE533:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:110:     put_ref(c,&s1,move_ref(&r4));
	.loc 2 110 5 discriminator 1 view .LVU883
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LBB536:
.LBB535:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 79 view .LVU884
	mov	QWORD PTR 224[rsp], r11	 # r4.buffer,
	.loc 1 90 86 is_stmt 1 view .LVU885
	.loc 1 90 104 view .LVU886
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 111 is_stmt 0 view .LVU887
	movzx	edx, cl	 # D.101736, r$8
.LVL236:
	.loc 1 90 111 view .LVU888
.LBE535:
.LBE536:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:110:     put_ref(c,&s1,move_ref(&r4));
	.loc 2 110 5 discriminator 1 view .LVU889
	mov	rcx, rdi	 #, tmp944
	mov	QWORD PTR 176[rsp], rax	 #, D.101736
	mov	QWORD PTR 184[rsp], rdx	 #, D.101736
	movq	rdx, xmm6	 #, tmp941
	call	put_ref	 #
.LVL237:
	.loc 2 111 5 is_stmt 1 view .LVU890
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:111:     if(c->fault) goto cleanup;
	.loc 2 111 7 is_stmt 0 view .LVU891
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L394	 #,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L394:
	.loc 2 112 5 is_stmt 1 view .LVU892
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:112:     if(!tick(c)) { MARK_SPAN(c,94,95); goto cleanup; }
	.loc 2 112 9 is_stmt 0 view .LVU893
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL238:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:112:     if(!tick(c)) { MARK_SPAN(c,94,95); goto cleanup; }
	.loc 2 112 7 discriminator 1 view .LVU894
	test	al, al	 # tmp1018
	je	.L508	 #,
	.loc 2 113 5 is_stmt 1 view .LVU895
	.loc 2 114 5 view .LVU896
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:114:     if(c->fault) goto cleanup;
	.loc 2 114 7 is_stmt 0 view .LVU897
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L395	 #,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L508:
	.loc 2 112 20 is_stmt 1 discriminator 1 view .LVU898
	.loc 2 112 20 discriminator 1 view .LVU899
	.loc 2 112 20 discriminator 1 view .LVU900
	.loc 2 112 20 view .LVU901
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:112:     if(!tick(c)) { MARK_SPAN(c,94,95); goto cleanup; }
	.loc 2 112 20 is_stmt 0 discriminator 1 view .LVU902
	movdqa	xmm0, XMMWORD PTR .LC26[rip]	 # tmp605,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp605
	.loc 2 112 20 is_stmt 1 view .LVU903
	.loc 2 112 40 view .LVU904
	jmp	.L78	 #
.L395:
	.loc 2 115 5 view .LVU905
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:115:     if(!tick(c)) { MARK_SPAN(c,101,107); goto cleanup; }
	.loc 2 115 9 is_stmt 0 view .LVU906
	call	tick	 #
.LVL239:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:115:     if(!tick(c)) { MARK_SPAN(c,101,107); goto cleanup; }
	.loc 2 115 7 discriminator 1 view .LVU907
	test	al, al	 # tmp1019
	jne	.L94	 #,
	.loc 2 115 20 is_stmt 1 discriminator 1 view .LVU908
	.loc 2 115 20 discriminator 1 view .LVU909
	.loc 2 115 20 discriminator 1 view .LVU910
	.loc 2 115 20 view .LVU911
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:115:     if(!tick(c)) { MARK_SPAN(c,101,107); goto cleanup; }
	.loc 2 115 20 is_stmt 0 discriminator 1 view .LVU912
	movdqa	xmm0, XMMWORD PTR .LC27[rip]	 # tmp607,
	lea	r13, 240[rsp]	 # _1143,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp607
	.loc 2 115 20 is_stmt 1 view .LVU913
	.loc 2 115 42 view .LVU914
	jmp	.L78	 #
.L94:
	.loc 2 116 5 view .LVU915
.LVL240:
.LBB537:
.LBI537:
	.loc 1 91 12 view .LVU916
.LBB538:
	.loc 1 91 35 view .LVU917
	.loc 1 91 57 view .LVU918
	.loc 1 91 74 view .LVU919
	.loc 1 91 74 is_stmt 0 view .LVU920
.LBE538:
.LBE537:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:116:     put_ref(c,&r6,borrow_ref(s1));
	.loc 2 116 5 discriminator 1 view .LVU921
	mov	rax, QWORD PTR 384[rsp]	 # D.101735, s1.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
	lea	r13, 240[rsp]	 # _1143,
	xor	r10d, r10d	 #
	mov	rdx, r13	 #, _1143
	mov	QWORD PTR 184[rsp], r10	 #,
	mov	QWORD PTR 176[rsp], rax	 #, D.101735
	call	put_ref	 #
.LVL241:
	.loc 2 117 5 is_stmt 1 view .LVU922
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:117:     if(c->fault) goto cleanup;
	.loc 2 117 7 is_stmt 0 view .LVU923
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L396	 #,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L396:
	.loc 2 118 5 is_stmt 1 view .LVU924
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:118:     if(!tick(c)) { MARK_SPAN(c,97,100); goto cleanup; }
	.loc 2 118 9 is_stmt 0 view .LVU925
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL242:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:118:     if(!tick(c)) { MARK_SPAN(c,97,100); goto cleanup; }
	.loc 2 118 7 discriminator 1 view .LVU926
	test	al, al	 # tmp1020
	jne	.L95	 #,
	.loc 2 118 20 is_stmt 1 discriminator 1 view .LVU927
	.loc 2 118 20 discriminator 1 view .LVU928
	.loc 2 118 20 discriminator 1 view .LVU929
	.loc 2 118 20 view .LVU930
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:118:     if(!tick(c)) { MARK_SPAN(c,97,100); goto cleanup; }
	.loc 2 118 20 is_stmt 0 discriminator 1 view .LVU931
	movdqa	xmm0, XMMWORD PTR .LC28[rip]	 # tmp612,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp612
	.loc 2 118 20 is_stmt 1 view .LVU932
	.loc 2 118 41 view .LVU933
	jmp	.L78	 #
.L95:
	.loc 2 119 5 view .LVU934
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:119:     r7 = (int64_t)r6.buffer->len;
	.loc 2 119 28 is_stmt 0 view .LVU935
	mov	rax, QWORD PTR 240[rsp]	 # r6.buffer, r6.buffer
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:120:     drop_ref(c,&r6);
	.loc 2 120 5 view .LVU936
	mov	rdx, r13	 #, _1143
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:119:     r7 = (int64_t)r6.buffer->len;
	.loc 2 119 8 view .LVU937
	mov	rax, QWORD PTR 8[rax]	 # r7, _86->len
	mov	QWORD PTR 112[rsp], rax	 # %sfp, r7
.LVL243:
	.loc 2 120 5 is_stmt 1 view .LVU938
	call	drop_ref	 #
.LVL244:
	.loc 2 121 5 view .LVU939
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:121:     if(c->fault) goto cleanup;
	.loc 2 121 7 is_stmt 0 view .LVU940
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L397	 #,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L397:
	.loc 2 122 5 is_stmt 1 view .LVU941
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:122:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 122 9 is_stmt 0 view .LVU942
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL245:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:122:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 122 7 discriminator 1 view .LVU943
	test	al, al	 # tmp1021
	je	.L509	 #,
	.loc 2 123 5 is_stmt 1 view .LVU944
	.loc 2 124 5 view .LVU945
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:124:     if(c->fault) goto cleanup;
	.loc 2 124 7 is_stmt 0 view .LVU946
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	je	.L398	 #,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
	jmp	.L78	 #
.L509:
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
.LVL246:
.L98:
	.loc 2 122 20 is_stmt 1 discriminator 1 view .LVU947
	.loc 2 122 20 discriminator 1 view .LVU948
	.loc 2 122 20 discriminator 1 view .LVU949
	.loc 2 122 20 view .LVU950
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:122:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 122 20 is_stmt 0 discriminator 1 view .LVU951
	movdqa	xmm0, XMMWORD PTR .LC29[rip]	 # tmp617,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp617
	.loc 2 122 20 is_stmt 1 view .LVU952
	.loc 2 122 40 view .LVU953
	jmp	.L78	 #
.LVL247:
.L398:
	.loc 2 125 5 view .LVU954
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:125:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 125 9 is_stmt 0 view .LVU955
	call	tick	 #
.LVL248:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:125:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 125 7 discriminator 1 view .LVU956
	test	al, al	 # tmp1022
	jne	.L218	 #,
	lea	rbx, 256[rsp]	 # _1141,
	lea	r12, 272[rsp]	 # _1140,
.LVL249:
.L99:
	.loc 2 125 20 is_stmt 1 discriminator 1 view .LVU957
	.loc 2 125 20 discriminator 1 view .LVU958
	.loc 2 125 20 discriminator 1 view .LVU959
	.loc 2 125 20 view .LVU960
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:125:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 125 20 is_stmt 0 discriminator 1 view .LVU961
	pxor	xmm0, xmm0	 # tmp619
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp619
	.loc 2 125 20 is_stmt 1 view .LVU962
	.loc 2 125 38 view .LVU963
	jmp	.L78	 #
.LVL250:
.L218:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:190:     MARK_SPAN(c,85,88);
	.loc 2 190 5 is_stmt 0 view .LVU964
	mov	QWORD PTR 104[rsp], r13	 # %sfp, _1143
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:123:     s2=r5;
	.loc 2 123 7 view .LVU965
	xor	eax, eax	 # s2
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:144:     MARK_SPAN(c,130,136);
	.loc 2 144 5 view .LVU966
	movdqa	xmm10, XMMWORD PTR .LC30[rip]	 # tmp993,
	lea	rbx, 256[rsp]	 # _1141,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:175:     MARK_SPAN(c,156,159);
	.loc 2 175 5 view .LVU967
	movdqa	xmm11, XMMWORD PTR .LC39[rip]	 # tmp994,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:190:     MARK_SPAN(c,85,88);
	.loc 2 190 5 view .LVU968
	mov	r13, QWORD PTR 136[rsp]	 # D.101733, %sfp
	mov	QWORD PTR 88[rsp], rbp	 # %sfp, _1147
	lea	r12, 272[rsp]	 # _1140,
	movdqa	xmm12, XMMWORD PTR .LC29[rip]	 # tmp995,
	mov	rbp, QWORD PTR 96[rsp]	 # D.101734, %sfp
	mov	QWORD PTR 96[rsp], rsi	 # %sfp, _1144
	mov	rsi, rax	 # s2, s2
.LVL251:
.L97:
	.loc 2 127 5 is_stmt 1 view .LVU969
	.loc 2 128 5 view .LVU970
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:128:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 128 9 is_stmt 0 view .LVU971
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL252:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:128:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 128 7 discriminator 1 view .LVU972
	test	al, al	 # tmp1023
	je	.L408	 #,
	.loc 2 129 5 is_stmt 1 view .LVU973
.LVL253:
	.loc 2 130 5 view .LVU974
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:130:     if(c->fault) goto cleanup;
	.loc 2 130 7 is_stmt 0 view .LVU975
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L407	 #,
	.loc 2 131 5 is_stmt 1 view .LVU976
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:131:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 131 9 is_stmt 0 view .LVU977
	call	tick	 #
.LVL254:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:131:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 131 7 discriminator 1 view .LVU978
	test	al, al	 # tmp1024
	je	.L408	 #,
	.loc 2 132 5 is_stmt 1 view .LVU979
	.loc 2 133 5 view .LVU980
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:133:     if(c->fault) goto cleanup;
	.loc 2 133 7 is_stmt 0 view .LVU981
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L409	 #,
	.loc 2 134 5 is_stmt 1 view .LVU982
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:134:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 134 9 is_stmt 0 view .LVU983
	call	tick	 #
.LVL255:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:134:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 134 7 discriminator 1 view .LVU984
	test	al, al	 # tmp1025
	je	.L410	 #,
	.loc 2 135 5 is_stmt 1 view .LVU985
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:135:     if(r9) goto b2; else goto b3;
	.loc 2 135 7 is_stmt 0 view .LVU986
	cmp	QWORD PTR 112[rsp], rsi	 # %sfp, s2
	jle	.L100	 #,
	.loc 2 135 12 is_stmt 1 discriminator 1 view .LVU987
.LDL2:
	.loc 2 136 5 view .LVU988
	.loc 2 137 5 view .LVU989
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:137:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 137 9 is_stmt 0 view .LVU990
	call	tick	 #
.LVL256:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:137:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 137 7 discriminator 1 view .LVU991
	test	al, al	 # tmp1026
	je	.L492	 #,
	.loc 2 138 5 is_stmt 1 view .LVU992
.LVL257:
.LBB539:
.LBI539:
	.loc 1 91 12 view .LVU993
.LBB540:
	.loc 1 91 35 view .LVU994
	.loc 1 91 57 view .LVU995
	.loc 1 91 74 view .LVU996
	.loc 1 91 74 is_stmt 0 view .LVU997
.LBE540:
.LBE539:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:138:     put_ref(c,&r10,borrow_ref(s1));
	.loc 2 138 5 discriminator 1 view .LVU998
	mov	rax, QWORD PTR 384[rsp]	 # D.101734, s1.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LBB542:
.LBB541:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:91: static Ref borrow_ref(Ref from) { PROFILE(ref_borrows); from.owns=false; return from; }
	.loc 1 91 81 view .LVU999
	xor	bpl, bpl	 # D.101734
.LVL258:
	.loc 1 91 81 view .LVU1000
.LBE541:
.LBE542:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:138:     put_ref(c,&r10,borrow_ref(s1));
	.loc 2 138 5 discriminator 1 view .LVU1001
	mov	rdx, rbx	 #, _1141
	mov	QWORD PTR 184[rsp], rbp	 #, D.101734
	mov	QWORD PTR 176[rsp], rax	 #, D.101734
	call	put_ref	 #
.LVL259:
	.loc 2 139 5 is_stmt 1 view .LVU1002
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:139:     if(c->fault) goto cleanup;
	.loc 2 139 7 is_stmt 0 view .LVU1003
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L411	 #,
	.loc 2 140 5 is_stmt 1 view .LVU1004
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:140:     if(!tick(c)) { MARK_SPAN(c,137,138); goto cleanup; }
	.loc 2 140 9 is_stmt 0 view .LVU1005
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL260:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:140:     if(!tick(c)) { MARK_SPAN(c,137,138); goto cleanup; }
	.loc 2 140 7 discriminator 1 view .LVU1006
	test	al, al	 # tmp1028
	je	.L510	 #,
	.loc 2 141 5 is_stmt 1 view .LVU1007
.LVL261:
	.loc 2 142 5 view .LVU1008
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:142:     if(c->fault) goto cleanup;
	.loc 2 142 7 is_stmt 0 view .LVU1009
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L412	 #,
	.loc 2 143 5 is_stmt 1 view .LVU1010
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:143:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 143 9 is_stmt 0 view .LVU1011
	call	tick	 #
.LVL262:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:143:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 143 7 discriminator 1 view .LVU1012
	test	al, al	 # tmp1029
	je	.L492	 #,
	.loc 2 144 5 is_stmt 1 view .LVU1013
	.loc 2 144 5 view .LVU1014
	.loc 2 144 5 view .LVU1015
	.loc 2 144 5 view .LVU1016
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:145:     r12 = get_i64(c,r10,r11);
	.loc 2 145 11 is_stmt 0 view .LVU1017
	mov	rdx, QWORD PTR 256[rsp]	 #, MEM[(struct Buffer * *)&r10]
	mov	r8, rsi	 #, s2
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:144:     MARK_SPAN(c,130,136);
	.loc 2 144 5 view .LVU1018
	movdqa	xmm9, xmm10	 # tmp955, tmp993
	movups	XMMWORD PTR 456[rsp], xmm10	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp993
	.loc 2 144 5 is_stmt 1 view .LVU1019
	.loc 2 145 5 view .LVU1020
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:145:     r12 = get_i64(c,r10,r11);
	.loc 2 145 11 is_stmt 0 view .LVU1021
	call	get_i64.isra.0	 #
.LVL263:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:146:     drop_ref(c,&r10);
	.loc 2 146 5 view .LVU1022
	mov	rdx, rbx	 #, _1141
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:145:     r12 = get_i64(c,r10,r11);
	.loc 2 145 11 view .LVU1023
	mov	QWORD PTR 136[rsp], rax	 # %sfp, tmp1030
.LVL264:
	.loc 2 146 5 is_stmt 1 view .LVU1024
	call	drop_ref	 #
.LVL265:
	.loc 2 147 5 view .LVU1025
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:147:     if(c->fault) goto cleanup;
	.loc 2 147 7 is_stmt 0 view .LVU1026
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L413	 #,
	.loc 2 148 5 is_stmt 1 view .LVU1027
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:148:     if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
	.loc 2 148 9 is_stmt 0 view .LVU1028
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL266:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:148:     if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
	.loc 2 148 7 discriminator 1 view .LVU1029
	test	al, al	 # tmp1031
	je	.L511	 #,
	.loc 2 149 5 is_stmt 1 view .LVU1030
.LVL267:
	.loc 2 150 5 view .LVU1031
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:150:     if(c->fault) goto cleanup;
	.loc 2 150 7 is_stmt 0 view .LVU1032
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L414	 #,
	.loc 2 151 5 is_stmt 1 view .LVU1033
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:151:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 151 9 is_stmt 0 view .LVU1034
	call	tick	 #
.LVL268:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:151:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 151 7 discriminator 1 view .LVU1035
	test	al, al	 # tmp1032
	je	.L415	 #,
	.loc 2 152 5 is_stmt 1 view .LVU1036
	.loc 2 152 5 view .LVU1037
	.loc 2 152 5 view .LVU1038
	.loc 2 152 5 view .LVU1039
.LBB543:
.LBB544:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:116:     int64_t out; if (__builtin_mul_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 116 22 is_stmt 0 view .LVU1040
	imul	rdx, QWORD PTR 136[rsp], 2	 # tmp641, %sfp,
.LBB545:
.LBB546:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 56 view .LVU1041
	mov	rax, QWORD PTR 448[rsp]	 # pretmp_419, c.fault
.LBE546:
.LBE545:
.LBE544:
.LBE543:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:152:     MARK_SPAN(c,130,136);
	.loc 2 152 5 view .LVU1042
	movups	XMMWORD PTR 456[rsp], xmm10	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp993
	.loc 2 152 5 is_stmt 1 view .LVU1043
	.loc 2 153 5 view .LVU1044
.LVL269:
.LBB552:
.LBI543:
	.loc 1 115 16 view .LVU1045
.LBB551:
	.loc 1 116 5 view .LVU1046
	.loc 1 116 18 view .LVU1047
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:116:     int64_t out; if (__builtin_mul_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 116 21 is_stmt 0 discriminator 1 view .LVU1048
	jno	.L109	 #,
.LVL270:
.L494:
.LBB549:
.LBB547:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 view .LVU1049
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL271:
	.loc 1 53 53 view .LVU1050
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
.LBE547:
.LBE549:
	.loc 1 116 56 is_stmt 1 discriminator 1 view .LVU1051
.LVL272:
.LBB550:
.LBI545:
	.loc 1 53 13 view .LVU1052
.LBB548:
	.loc 1 53 50 view .LVU1053
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU1054
	test	rax, rax	 # pretmp_419
	jne	.L78	 #,
.LVL273:
.L115:
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU1055
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU1056
	lea	rax, .LC33[rip]	 # tmp1246,
	mov	QWORD PTR 448[rsp], rax	 # c.fault, tmp1246
	jmp	.L78	 #
.LVL274:
.L408:
	.loc 1 53 73 discriminator 1 view .LVU1057
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL275:
	.loc 1 53 73 discriminator 1 view .LVU1058
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L98	 #
.LVL276:
.L109:
	.loc 1 53 73 discriminator 1 view .LVU1059
.LBE548:
.LBE550:
	.loc 1 116 78 is_stmt 1 discriminator 3 view .LVU1060
	.loc 1 116 78 is_stmt 0 discriminator 3 view .LVU1061
.LBE551:
.LBE552:
	.loc 2 154 5 is_stmt 1 view .LVU1062
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:154:     if(c->fault) goto cleanup;
	.loc 2 154 7 is_stmt 0 view .LVU1063
	test	rax, rax	 # pretmp_419
	jne	.L416	 #,
	.loc 2 155 5 is_stmt 1 view .LVU1064
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:155:     if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
	.loc 2 155 9 is_stmt 0 view .LVU1065
	call	tick	 #
.LVL277:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:155:     if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
	.loc 2 155 7 discriminator 1 view .LVU1066
	test	al, al	 # tmp1033
	je	.L512	 #,
	.loc 2 156 5 is_stmt 1 view .LVU1067
.LVL278:
	.loc 2 157 5 view .LVU1068
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:157:     if(c->fault) goto cleanup;
	.loc 2 157 7 is_stmt 0 view .LVU1069
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L417	 #,
	.loc 2 158 5 is_stmt 1 view .LVU1070
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:158:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 158 9 is_stmt 0 view .LVU1071
	call	tick	 #
.LVL279:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:158:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 158 7 discriminator 1 view .LVU1072
	test	al, al	 # tmp1034
	je	.L418	 #,
	.loc 2 159 5 is_stmt 1 view .LVU1073
	.loc 2 159 5 view .LVU1074
	.loc 2 159 5 view .LVU1075
	.loc 2 159 5 view .LVU1076
	.loc 2 159 5 view .LVU1077
	.loc 2 160 5 view .LVU1078
.LVL280:
.LBB553:
.LBI553:
	.loc 1 109 16 view .LVU1079
.LBB554:
	.loc 1 110 5 view .LVU1080
	.loc 1 110 18 view .LVU1081
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 21 is_stmt 0 discriminator 1 view .LVU1082
	add	rdx, 1	 # tmp641,
.LVL281:
.LBB555:
.LBB556:
.LBB557:
.LBB558:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 56 view .LVU1083
	mov	rax, QWORD PTR 448[rsp]	 # pretmp_471, c.fault
.LBE558:
.LBE557:
.LBE556:
.LBE555:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 21 discriminator 1 view .LVU1084
	mov	QWORD PTR 136[rsp], rdx	 # %sfp, tmp641
.LVL282:
	.loc 1 110 21 discriminator 1 view .LVU1085
	jo	.L494	 #,
	.loc 1 110 78 is_stmt 1 discriminator 3 view .LVU1086
.LVL283:
	.loc 1 110 78 is_stmt 0 discriminator 3 view .LVU1087
.LBE554:
.LBE553:
	.loc 2 161 5 is_stmt 1 view .LVU1088
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:161:     if(c->fault) goto cleanup;
	.loc 2 161 7 is_stmt 0 view .LVU1089
	test	rax, rax	 # pretmp_471
	jne	.L419	 #,
	.loc 2 162 5 is_stmt 1 view .LVU1090
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:162:     if(!tick(c)) { MARK_SPAN(c,118,121); goto cleanup; }
	.loc 2 162 9 is_stmt 0 view .LVU1091
	call	tick	 #
.LVL284:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:162:     if(!tick(c)) { MARK_SPAN(c,118,121); goto cleanup; }
	.loc 2 162 7 discriminator 1 view .LVU1092
	test	al, al	 # tmp1035
	je	.L513	 #,
	.loc 2 163 5 is_stmt 1 view .LVU1093
.LVL285:
	.loc 2 164 5 view .LVU1094
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:164:     if(c->fault) goto cleanup;
	.loc 2 164 7 is_stmt 0 view .LVU1095
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L420	 #,
	.loc 2 165 5 is_stmt 1 view .LVU1096
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:165:     if(!tick(c)) { MARK_SPAN(c,160,163); goto cleanup; }
	.loc 2 165 9 is_stmt 0 view .LVU1097
	call	tick	 #
.LVL286:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:165:     if(!tick(c)) { MARK_SPAN(c,160,163); goto cleanup; }
	.loc 2 165 7 discriminator 1 view .LVU1098
	test	al, al	 # tmp1036
	je	.L514	 #,
	.loc 2 166 5 is_stmt 1 view .LVU1099
.LVL287:
.LBB559:
.LBI559:
	.loc 1 91 12 view .LVU1100
.LBB560:
	.loc 1 91 35 view .LVU1101
	.loc 1 91 57 view .LVU1102
	.loc 1 91 74 view .LVU1103
	.loc 1 91 74 is_stmt 0 view .LVU1104
.LBE560:
.LBE559:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:166:     put_ref(c,&r17,borrow_ref(s1));
	.loc 2 166 5 discriminator 1 view .LVU1105
	mov	rax, QWORD PTR 384[rsp]	 # D.101733, s1.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LBB562:
.LBB561:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:91: static Ref borrow_ref(Ref from) { PROFILE(ref_borrows); from.owns=false; return from; }
	.loc 1 91 81 view .LVU1106
	xor	r13b, r13b	 # D.101733
.LVL288:
	.loc 1 91 81 view .LVU1107
.LBE561:
.LBE562:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:166:     put_ref(c,&r17,borrow_ref(s1));
	.loc 2 166 5 discriminator 1 view .LVU1108
	mov	rdx, r12	 #, _1140
.LVL289:
	.loc 2 166 5 discriminator 1 view .LVU1109
	mov	QWORD PTR 184[rsp], r13	 #, D.101733
	mov	QWORD PTR 176[rsp], rax	 #, D.101733
	call	put_ref	 #
.LVL290:
	.loc 2 167 5 is_stmt 1 view .LVU1110
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:167:     if(c->fault) goto cleanup;
	.loc 2 167 7 is_stmt 0 view .LVU1111
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L421	 #,
	.loc 2 168 5 is_stmt 1 view .LVU1112
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:168:     if(!tick(c)) { MARK_SPAN(c,172,173); goto cleanup; }
	.loc 2 168 9 is_stmt 0 view .LVU1113
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL291:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:168:     if(!tick(c)) { MARK_SPAN(c,172,173); goto cleanup; }
	.loc 2 168 7 discriminator 1 view .LVU1114
	test	al, al	 # tmp1037
	je	.L515	 #,
	.loc 2 169 5 is_stmt 1 view .LVU1115
.LVL292:
	.loc 2 170 5 view .LVU1116
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:170:     if(c->fault) goto cleanup;
	.loc 2 170 7 is_stmt 0 view .LVU1117
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L422	 #,
	.loc 2 171 5 is_stmt 1 view .LVU1118
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:171:     if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
	.loc 2 171 9 is_stmt 0 view .LVU1119
	call	tick	 #
.LVL293:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:171:     if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
	.loc 2 171 7 discriminator 1 view .LVU1120
	test	al, al	 # tmp1038
	je	.L516	 #,
	.loc 2 172 5 is_stmt 1 view .LVU1121
.LVL294:
	.loc 2 173 5 view .LVU1122
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:173:     if(c->fault) goto cleanup;
	.loc 2 173 7 is_stmt 0 view .LVU1123
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L423	 #,
	.loc 2 174 5 is_stmt 1 view .LVU1124
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:174:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 174 9 is_stmt 0 view .LVU1125
	call	tick	 #
.LVL295:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:174:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 174 7 discriminator 1 view .LVU1126
	test	al, al	 # tmp1039
	je	.L517	 #,
	.loc 2 175 5 is_stmt 1 view .LVU1127
	.loc 2 175 5 view .LVU1128
	.loc 2 175 5 view .LVU1129
	.loc 2 175 5 view .LVU1130
	mov	rax, QWORD PTR 272[rsp]	 # _328, MEM[(struct Buffer * *)&r17]
	movdqa	xmm9, xmm11	 # tmp957, tmp994
	movups	XMMWORD PTR 456[rsp], xmm11	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp994
	.loc 2 175 5 view .LVU1131
	.loc 2 176 5 view .LVU1132
.LVL296:
.LBB563:
.LBI563:
	.loc 1 127 13 view .LVU1133
.LBB564:
	.loc 1 127 69 view .LVU1134
.LBB565:
.LBI565:
	.loc 1 123 13 view .LVU1135
.LBB566:
	.loc 1 124 5 view .LVU1136
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:124:     if (index<0 || (uint64_t)index>=r.buffer->len) {fail(c,"E_BOUNDS");return false;} return true;
	.loc 1 124 17 is_stmt 0 discriminator 2 view .LVU1137
	cmp	rsi, QWORD PTR 8[rax]	 # s2, _328->len
	jnb	.L518	 #,
.LVL297:
	.loc 1 124 17 discriminator 2 view .LVU1138
.LBE566:
.LBE565:
	.loc 1 127 93 is_stmt 1 discriminator 1 view .LVU1139
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:127: static void set_i64(Context *c,Ref r,int64_t index,int64_t value) { if(index_ok(c,r,index)) r.buffer->data[index]=value; }
	.loc 1 127 114 is_stmt 0 discriminator 1 view .LVU1140
	mov	rax, QWORD PTR [rax]	 # _328->data, _328->data
.LVL298:
	.loc 1 127 114 discriminator 1 view .LVU1141
	mov	rdx, QWORD PTR 136[rsp]	 # tmp646, %sfp
	mov	QWORD PTR [rax+rsi*8], rdx	 # *_363, tmp646
.L122:
.LVL299:
	.loc 1 127 114 discriminator 1 view .LVU1142
.LBE564:
.LBE563:
	.loc 2 177 5 is_stmt 1 view .LVU1143
	mov	rdx, r12	 #, _1140
	mov	rcx, rdi	 #, tmp944
	call	drop_ref	 #
.LVL300:
	.loc 2 178 5 view .LVU1144
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:178:     if(c->fault) goto cleanup;
	.loc 2 178 7 is_stmt 0 view .LVU1145
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L424	 #,
	.loc 2 179 5 is_stmt 1 view .LVU1146
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:179:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 179 9 is_stmt 0 view .LVU1147
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL301:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:179:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 179 7 discriminator 1 view .LVU1148
	test	al, al	 # tmp1040
	je	.L427	 #,
	.loc 2 180 5 is_stmt 1 view .LVU1149
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:180:     if(c->fault) goto cleanup;
	.loc 2 180 7 is_stmt 0 view .LVU1150
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L426	 #,
	.loc 2 181 5 is_stmt 1 view .LVU1151
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:181:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 181 9 is_stmt 0 view .LVU1152
	call	tick	 #
.LVL302:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:181:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 181 7 discriminator 1 view .LVU1153
	test	al, al	 # tmp1041
	je	.L427	 #,
	.loc 2 182 5 is_stmt 1 view .LVU1154
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:182:     if(c->fault) goto cleanup;
	.loc 2 182 7 is_stmt 0 view .LVU1155
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L428	 #,
	.loc 2 183 5 is_stmt 1 view .LVU1156
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:183:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 183 9 is_stmt 0 view .LVU1157
	call	tick	 #
.LVL303:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:183:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 183 7 discriminator 1 view .LVU1158
	test	al, al	 # tmp1042
	je	.L432	 #,
	.loc 2 184 5 is_stmt 1 view .LVU1159
.LVL304:
	.loc 2 185 5 view .LVU1160
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:185:     if(c->fault) goto cleanup;
	.loc 2 185 7 is_stmt 0 view .LVU1161
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L429	 #,
	.loc 2 186 5 is_stmt 1 view .LVU1162
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:186:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 186 9 is_stmt 0 view .LVU1163
	call	tick	 #
.LVL305:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:186:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 186 7 discriminator 1 view .LVU1164
	test	al, al	 # tmp1043
	je	.L432	 #,
	.loc 2 187 5 is_stmt 1 view .LVU1165
.LVL306:
	.loc 2 188 5 view .LVU1166
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:188:     if(c->fault) goto cleanup;
	.loc 2 188 7 is_stmt 0 view .LVU1167
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L431	 #,
	.loc 2 189 5 is_stmt 1 view .LVU1168
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:189:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 189 9 is_stmt 0 view .LVU1169
	call	tick	 #
.LVL307:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:189:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 189 7 discriminator 1 view .LVU1170
	test	al, al	 # tmp1044
	je	.L432	 #,
	.loc 2 190 5 is_stmt 1 view .LVU1171
	.loc 2 190 5 view .LVU1172
	.loc 2 190 5 view .LVU1173
	.loc 2 190 5 view .LVU1174
	movups	XMMWORD PTR 456[rsp], xmm12	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp995
	.loc 2 190 5 view .LVU1175
	.loc 2 191 5 view .LVU1176
.LVL308:
.LBB574:
.LBI574:
	.loc 1 109 16 view .LVU1177
.LBB575:
	.loc 1 110 5 view .LVU1178
	.loc 1 110 18 view .LVU1179
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 is_stmt 0 view .LVU1180
	add	rsi, 1	 # s2,
.LVL309:
	.loc 1 110 78 is_stmt 1 discriminator 3 view .LVU1181
	.loc 1 110 78 is_stmt 0 discriminator 3 view .LVU1182
.LBE575:
.LBE574:
	.loc 2 192 5 is_stmt 1 view .LVU1183
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:192:     if(c->fault) goto cleanup;
	.loc 2 192 7 is_stmt 0 view .LVU1184
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L433	 #,
	.loc 2 193 5 is_stmt 1 view .LVU1185
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:193:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 193 9 is_stmt 0 view .LVU1186
	call	tick	 #
.LVL310:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:193:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 193 7 discriminator 1 view .LVU1187
	test	al, al	 # tmp1045
	je	.L434	 #,
	.loc 2 194 5 is_stmt 1 view .LVU1188
.LVL311:
	.loc 2 195 5 view .LVU1189
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:195:     if(c->fault) goto cleanup;
	.loc 2 195 7 is_stmt 0 view .LVU1190
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L435	 #,
	.loc 2 196 5 is_stmt 1 view .LVU1191
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:196:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 196 9 is_stmt 0 view .LVU1192
	call	tick	 #
.LVL312:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:196:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 196 7 discriminator 1 view .LVU1193
	test	al, al	 # tmp1046
	jne	.L97	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:196:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 196 20 discriminator 1 view .LVU1194
	pxor	xmm0, xmm0	 # tmp674
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL313:
	.loc 2 196 20 discriminator 1 view .LVU1195
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 196 20 is_stmt 1 discriminator 1 view .LVU1196
	.loc 2 196 20 discriminator 1 view .LVU1197
	.loc 2 196 20 discriminator 1 view .LVU1198
	.loc 2 196 20 view .LVU1199
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:196:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 196 20 is_stmt 0 discriminator 1 view .LVU1200
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp674
	.loc 2 196 20 is_stmt 1 view .LVU1201
	.loc 2 196 38 view .LVU1202
	jmp	.L78	 #
.LVL314:
.L415:
	.loc 2 196 38 is_stmt 0 view .LVU1203
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL315:
	.loc 2 196 38 view .LVU1204
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
.LVL316:
.L102:
	.loc 2 137 20 is_stmt 1 discriminator 1 view .LVU1205
	.loc 2 137 20 discriminator 1 view .LVU1206
	.loc 2 137 20 discriminator 1 view .LVU1207
	.loc 2 137 20 view .LVU1208
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:137:     if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
	.loc 2 137 20 is_stmt 0 discriminator 1 view .LVU1209
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp955
	.loc 2 137 20 is_stmt 1 view .LVU1210
	.loc 2 137 42 view .LVU1211
	jmp	.L78	 #
.LVL317:
.L511:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:148:     if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
	.loc 2 148 20 is_stmt 0 discriminator 1 view .LVU1212
	movdqa	xmm0, XMMWORD PTR .LC32[rip]	 # tmp638,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL318:
	.loc 2 148 20 discriminator 1 view .LVU1213
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 148 20 is_stmt 1 discriminator 1 view .LVU1214
	.loc 2 148 20 discriminator 1 view .LVU1215
	.loc 2 148 20 discriminator 1 view .LVU1216
	.loc 2 148 20 view .LVU1217
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:148:     if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
	.loc 2 148 20 is_stmt 0 discriminator 1 view .LVU1218
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp638
	.loc 2 148 20 is_stmt 1 view .LVU1219
	.loc 2 148 42 view .LVU1220
	jmp	.L78	 #
.LVL319:
.L413:
	.loc 2 148 42 is_stmt 0 view .LVU1221
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL320:
	.loc 2 148 42 view .LVU1222
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL321:
.L414:
	.loc 2 148 42 view .LVU1223
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL322:
	.loc 2 148 42 view .LVU1224
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL323:
.L435:
	.loc 2 148 42 view .LVU1225
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL324:
	.loc 2 148 42 view .LVU1226
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL325:
.L434:
	.loc 2 148 42 view .LVU1227
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL326:
	.loc 2 148 42 view .LVU1228
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL327:
.L433:
	.loc 2 148 42 view .LVU1229
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL328:
	.loc 2 148 42 view .LVU1230
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL329:
.L431:
	.loc 2 148 42 view .LVU1231
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL330:
	.loc 2 148 42 view .LVU1232
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL331:
.L429:
	.loc 2 148 42 view .LVU1233
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL332:
	.loc 2 148 42 view .LVU1234
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL333:
.L432:
	.loc 2 148 42 view .LVU1235
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL334:
	.loc 2 148 42 view .LVU1236
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
.LVL335:
.L104:
	.loc 2 183 20 is_stmt 1 discriminator 1 view .LVU1237
	.loc 2 183 20 discriminator 1 view .LVU1238
	.loc 2 183 20 discriminator 1 view .LVU1239
	.loc 2 183 20 view .LVU1240
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:183:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 183 20 is_stmt 0 discriminator 1 view .LVU1241
	movdqa	xmm0, XMMWORD PTR .LC29[rip]	 # tmp668,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp668
	.loc 2 183 20 is_stmt 1 view .LVU1242
	.loc 2 183 40 view .LVU1243
	jmp	.L78	 #
.LVL336:
.L428:
	.loc 2 183 40 is_stmt 0 view .LVU1244
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL337:
	.loc 2 183 40 view .LVU1245
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL338:
.L426:
	.loc 2 183 40 view .LVU1246
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL339:
	.loc 2 183 40 view .LVU1247
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL340:
.L427:
	.loc 2 183 40 view .LVU1248
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL341:
	.loc 2 183 40 view .LVU1249
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
.L123:
	.loc 2 174 20 is_stmt 1 discriminator 1 view .LVU1250
	.loc 2 174 20 discriminator 1 view .LVU1251
	.loc 2 174 20 discriminator 1 view .LVU1252
	.loc 2 174 20 view .LVU1253
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:174:     if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
	.loc 2 174 20 is_stmt 0 discriminator 1 view .LVU1254
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp957
	.loc 2 174 20 is_stmt 1 view .LVU1255
	.loc 2 174 42 view .LVU1256
	jmp	.L78	 #
.LVL342:
.L424:
	.loc 2 174 42 is_stmt 0 view .LVU1257
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL343:
	.loc 2 174 42 view .LVU1258
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL344:
.L518:
.LBB576:
.LBB573:
.LBB572:
.LBB571:
.LBB567:
.LBI567:
	.loc 1 123 13 is_stmt 1 view .LVU1259
.LBB568:
	.loc 1 124 53 discriminator 3 view .LVU1260
.LBB569:
.LBI569:
	.loc 1 53 13 view .LVU1261
.LBB570:
	.loc 1 53 50 view .LVU1262
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU1263
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L122	 #,
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU1264
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU1265
	lea	rax, .LC7[rip]	 # tmp1248,
.LVL345:
	.loc 1 53 73 discriminator 1 view .LVU1266
	mov	QWORD PTR 448[rsp], rax	 # c.fault, tmp1248
	jmp	.L122	 #
.LVL346:
.L517:
	.loc 1 53 73 discriminator 1 view .LVU1267
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL347:
	.loc 1 53 73 discriminator 1 view .LVU1268
	movdqa	xmm9, XMMWORD PTR .LC39[rip]	 # tmp957,
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L123	 #
.LVL348:
.L423:
	.loc 1 53 73 discriminator 1 view .LVU1269
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL349:
	.loc 1 53 73 discriminator 1 view .LVU1270
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL350:
.L516:
	.loc 1 53 73 discriminator 1 view .LVU1271
.LBE570:
.LBE569:
.LBE568:
.LBE567:
.LBE571:
.LBE572:
.LBE573:
.LBE576:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:171:     if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
	.loc 2 171 20 discriminator 1 view .LVU1272
	movdqa	xmm0, XMMWORD PTR .LC38[rip]	 # tmp657,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL351:
	.loc 2 171 20 discriminator 1 view .LVU1273
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 171 20 is_stmt 1 discriminator 1 view .LVU1274
	.loc 2 171 20 discriminator 1 view .LVU1275
	.loc 2 171 20 discriminator 1 view .LVU1276
	.loc 2 171 20 view .LVU1277
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:171:     if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
	.loc 2 171 20 is_stmt 0 discriminator 1 view .LVU1278
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp657
	.loc 2 171 20 is_stmt 1 view .LVU1279
	.loc 2 171 42 view .LVU1280
	jmp	.L78	 #
.LVL352:
.L422:
	.loc 2 171 42 is_stmt 0 view .LVU1281
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL353:
	.loc 2 171 42 view .LVU1282
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL354:
.L515:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:168:     if(!tick(c)) { MARK_SPAN(c,172,173); goto cleanup; }
	.loc 2 168 20 discriminator 1 view .LVU1283
	movdqa	xmm0, XMMWORD PTR .LC37[rip]	 # tmp655,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL355:
	.loc 2 168 20 discriminator 1 view .LVU1284
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 168 20 is_stmt 1 discriminator 1 view .LVU1285
	.loc 2 168 20 discriminator 1 view .LVU1286
	.loc 2 168 20 discriminator 1 view .LVU1287
	.loc 2 168 20 view .LVU1288
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:168:     if(!tick(c)) { MARK_SPAN(c,172,173); goto cleanup; }
	.loc 2 168 20 is_stmt 0 discriminator 1 view .LVU1289
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp655
	.loc 2 168 20 is_stmt 1 view .LVU1290
	.loc 2 168 42 view .LVU1291
	jmp	.L78	 #
.LVL356:
.L421:
	.loc 2 168 42 is_stmt 0 view .LVU1292
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL357:
	.loc 2 168 42 view .LVU1293
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL358:
.L514:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:165:     if(!tick(c)) { MARK_SPAN(c,160,163); goto cleanup; }
	.loc 2 165 20 discriminator 1 view .LVU1294
	movdqa	xmm0, XMMWORD PTR .LC36[rip]	 # tmp650,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL359:
	.loc 2 165 20 discriminator 1 view .LVU1295
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 165 20 is_stmt 1 discriminator 1 view .LVU1296
	.loc 2 165 20 discriminator 1 view .LVU1297
	.loc 2 165 20 discriminator 1 view .LVU1298
	.loc 2 165 20 view .LVU1299
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:165:     if(!tick(c)) { MARK_SPAN(c,160,163); goto cleanup; }
	.loc 2 165 20 is_stmt 0 discriminator 1 view .LVU1300
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp650
	.loc 2 165 20 is_stmt 1 view .LVU1301
	.loc 2 165 42 view .LVU1302
	jmp	.L78	 #
.LVL360:
.L420:
	.loc 2 165 42 is_stmt 0 view .LVU1303
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL361:
	.loc 2 165 42 view .LVU1304
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL362:
.L513:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:162:     if(!tick(c)) { MARK_SPAN(c,118,121); goto cleanup; }
	.loc 2 162 20 discriminator 1 view .LVU1305
	movdqa	xmm0, XMMWORD PTR .LC35[rip]	 # tmp648,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL363:
	.loc 2 162 20 discriminator 1 view .LVU1306
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 162 20 is_stmt 1 discriminator 1 view .LVU1307
	.loc 2 162 20 discriminator 1 view .LVU1308
	.loc 2 162 20 discriminator 1 view .LVU1309
	.loc 2 162 20 view .LVU1310
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:162:     if(!tick(c)) { MARK_SPAN(c,118,121); goto cleanup; }
	.loc 2 162 20 is_stmt 0 discriminator 1 view .LVU1311
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp648
	.loc 2 162 20 is_stmt 1 view .LVU1312
	.loc 2 162 42 view .LVU1313
	jmp	.L78	 #
.LVL364:
.L419:
	.loc 2 162 42 is_stmt 0 view .LVU1314
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL365:
	.loc 2 162 42 view .LVU1315
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL366:
.L418:
	.loc 2 162 42 view .LVU1316
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL367:
	.loc 2 162 42 view .LVU1317
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL368:
.L417:
	.loc 2 162 42 view .LVU1318
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL369:
	.loc 2 162 42 view .LVU1319
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL370:
.L512:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:155:     if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
	.loc 2 155 20 discriminator 1 view .LVU1320
	movdqa	xmm0, XMMWORD PTR .LC34[rip]	 # tmp644,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL371:
	.loc 2 155 20 discriminator 1 view .LVU1321
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 155 20 is_stmt 1 discriminator 1 view .LVU1322
	.loc 2 155 20 discriminator 1 view .LVU1323
	.loc 2 155 20 discriminator 1 view .LVU1324
	.loc 2 155 20 view .LVU1325
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:155:     if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
	.loc 2 155 20 is_stmt 0 discriminator 1 view .LVU1326
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp644
	.loc 2 155 20 is_stmt 1 view .LVU1327
	.loc 2 155 42 view .LVU1328
	jmp	.L78	 #
.LVL372:
.L416:
	.loc 2 155 42 is_stmt 0 view .LVU1329
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL373:
	.loc 2 155 42 view .LVU1330
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL374:
.L412:
	.loc 2 155 42 view .LVU1331
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL375:
	.loc 2 155 42 view .LVU1332
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL376:
.L510:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:140:     if(!tick(c)) { MARK_SPAN(c,137,138); goto cleanup; }
	.loc 2 140 20 discriminator 1 view .LVU1333
	movdqa	xmm0, XMMWORD PTR .LC31[rip]	 # tmp630,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL377:
	.loc 2 140 20 discriminator 1 view .LVU1334
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 140 20 is_stmt 1 discriminator 1 view .LVU1335
	.loc 2 140 20 discriminator 1 view .LVU1336
	.loc 2 140 20 discriminator 1 view .LVU1337
	.loc 2 140 20 view .LVU1338
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:140:     if(!tick(c)) { MARK_SPAN(c,137,138); goto cleanup; }
	.loc 2 140 20 is_stmt 0 discriminator 1 view .LVU1339
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp630
	.loc 2 140 20 is_stmt 1 view .LVU1340
	.loc 2 140 42 view .LVU1341
	jmp	.L78	 #
.LVL378:
.L411:
	.loc 2 140 42 is_stmt 0 view .LVU1342
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL379:
	.loc 2 140 42 view .LVU1343
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL380:
.L492:
	.loc 2 140 42 view .LVU1344
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL381:
	.loc 2 140 42 view .LVU1345
	movdqa	xmm9, XMMWORD PTR .LC30[rip]	 # tmp955,
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L102	 #
.LVL382:
.L100:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:199:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 199 9 view .LVU1346
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL383:
	.loc 2 199 9 view .LVU1347
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	.loc 2 135 26 is_stmt 1 discriminator 2 view .LVU1348
.LDL3:
	.loc 2 198 5 view .LVU1349
	.loc 2 199 5 view .LVU1350
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:199:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 199 9 is_stmt 0 view .LVU1351
	call	tick	 #
.LVL384:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:199:     if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
	.loc 2 199 7 discriminator 1 view .LVU1352
	test	al, al	 # tmp1027
	je	.L104	 #,
	.loc 2 200 5 is_stmt 1 view .LVU1353
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:200:     if(c->fault) goto cleanup;
	.loc 2 200 7 is_stmt 0 view .LVU1354
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 201 5 is_stmt 1 view .LVU1355
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:201:     if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
	.loc 2 201 9 is_stmt 0 view .LVU1356
	call	tick	 #
.LVL385:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:201:     if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
	.loc 2 201 7 discriminator 1 view .LVU1357
	test	al, al	 # tmp1047
	je	.L127	 #,
	.loc 2 202 5 is_stmt 1 view .LVU1358
	.loc 2 203 5 view .LVU1359
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:203:     if(c->fault) goto cleanup;
	.loc 2 203 7 is_stmt 0 view .LVU1360
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 204 5 is_stmt 1 view .LVU1361
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:204:     if(!tick(c)) { MARK_SPAN(c,204,210); goto cleanup; }
	.loc 2 204 9 is_stmt 0 view .LVU1362
	call	tick	 #
.LVL386:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:204:     if(!tick(c)) { MARK_SPAN(c,204,210); goto cleanup; }
	.loc 2 204 7 discriminator 1 view .LVU1363
	test	al, al	 # tmp1048
	je	.L519	 #,
	.loc 2 205 5 is_stmt 1 view .LVU1364
.LVL387:
	.loc 2 206 5 view .LVU1365
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:206:     if(c->fault) goto cleanup;
	.loc 2 206 7 is_stmt 0 view .LVU1366
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 207 5 is_stmt 1 view .LVU1367
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:207:     if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
	.loc 2 207 9 is_stmt 0 view .LVU1368
	call	tick	 #
.LVL388:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:207:     if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
	.loc 2 207 7 discriminator 1 view .LVU1369
	test	al, al	 # tmp1049
	je	.L127	 #,
	.loc 2 208 5 is_stmt 1 view .LVU1370
	.loc 2 208 5 view .LVU1371
	.loc 2 208 5 view .LVU1372
	.loc 2 208 5 view .LVU1373
	movdqa	xmm0, XMMWORD PTR .LC40[rip]	 # tmp680,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:209:     put_ref(c,&r26,allocate_ref(c,r24>=r25 ? 0 : (uint64_t)r25-(uint64_t)r24));
	.loc 2 209 5 is_stmt 0 discriminator 4 view .LVU1374
	mov	rcx, QWORD PTR 128[rsp]	 #, %sfp
	mov	r8d, 100000	 #,
	mov	rdx, rdi	 #, tmp944
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:208:     MARK_SPAN(c,201,202);
	.loc 2 208 5 view .LVU1375
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp680
	.loc 2 208 5 is_stmt 1 view .LVU1376
	.loc 2 209 5 view .LVU1377
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:209:     put_ref(c,&r26,allocate_ref(c,r24>=r25 ? 0 : (uint64_t)r25-(uint64_t)r24));
	.loc 2 209 5 is_stmt 0 discriminator 4 view .LVU1378
	call	allocate_ref	 #
.LVL389:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:209:     put_ref(c,&r26,allocate_ref(c,r24>=r25 ? 0 : (uint64_t)r25-(uint64_t)r24));
	.loc 2 209 5 discriminator 1 view .LVU1379
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
	lea	rdx, 288[rsp]	 # tmp684,
	mov	rcx, rdi	 #, tmp944
	call	put_ref	 #
.LVL390:
	.loc 2 210 5 is_stmt 1 view .LVU1380
.LBB577:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:211:     for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
	.loc 2 211 16 is_stmt 0 view .LVU1381
	xor	edx, edx	 # i
.LBE577:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:210:     if(c->fault) goto cleanup;
	.loc 2 210 7 view .LVU1382
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
.L128:
.LVL391:
.LBB580:
	.loc 2 211 21 is_stmt 1 discriminator 4 view .LVU1383
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:211:     for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
	.loc 2 211 25 is_stmt 0 discriminator 4 view .LVU1384
	mov	r8, QWORD PTR 288[rsp]	 # _159, r26.buffer
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:211:     for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
	.loc 2 211 21 discriminator 4 view .LVU1385
	cmp	rdx, QWORD PTR 8[r8]	 # i, _159->len
	jnb	.L520	 #,
	.loc 2 211 45 is_stmt 1 discriminator 5 view .LVU1386
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:211:     for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
	.loc 2 211 49 is_stmt 0 discriminator 5 view .LVU1387
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL392:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:211:     for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
	.loc 2 211 47 discriminator 5 view .LVU1388
	test	al, al	 # tmp1050
	je	.L78	 #,
	.loc 2 211 72 is_stmt 1 discriminator 3 view .LVU1389
.LVL393:
.LBB578:
.LBI578:
	.loc 1 107 16 view .LVU1390
.LBB579:
	.loc 1 107 47 view .LVU1391
	.loc 1 107 58 view .LVU1392
	.loc 1 107 78 view .LVU1393
	.loc 1 107 78 is_stmt 0 view .LVU1394
.LBE579:
.LBE578:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:211:     for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
	.loc 2 211 91 discriminator 1 view .LVU1395
	mov	rax, QWORD PTR [r8]	 # _159->data, _159->data
	mov	QWORD PTR [rax+rdx*8], rdx	 # *_163, i
	.loc 2 211 38 is_stmt 1 discriminator 1 view .LVU1396
	add	rdx, 1	 # i,
.LVL394:
	.loc 2 211 38 is_stmt 0 discriminator 1 view .LVU1397
	jmp	.L128	 #
.LVL395:
.L410:
	.loc 2 211 38 discriminator 1 view .LVU1398
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL396:
	.loc 2 211 38 discriminator 1 view .LVU1399
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L99	 #
.LVL397:
.L520:
	.loc 2 211 38 discriminator 1 view .LVU1400
.LBE580:
	.loc 2 212 5 is_stmt 1 view .LVU1401
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:212:     if(c->fault) goto cleanup;
	.loc 2 212 7 is_stmt 0 view .LVU1402
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 213 5 is_stmt 1 view .LVU1403
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:213:     if(!tick(c)) { MARK_SPAN(c,186,189); goto cleanup; }
	.loc 2 213 9 is_stmt 0 view .LVU1404
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL398:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:213:     if(!tick(c)) { MARK_SPAN(c,186,189); goto cleanup; }
	.loc 2 213 7 discriminator 1 view .LVU1405
	test	al, al	 # tmp1051
	jne	.L130	 #,
	.loc 2 213 20 is_stmt 1 discriminator 1 view .LVU1406
	.loc 2 213 20 discriminator 1 view .LVU1407
	.loc 2 213 20 discriminator 1 view .LVU1408
	.loc 2 213 20 view .LVU1409
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:213:     if(!tick(c)) { MARK_SPAN(c,186,189); goto cleanup; }
	.loc 2 213 20 is_stmt 0 discriminator 1 view .LVU1410
	movdqa	xmm0, XMMWORD PTR .LC42[rip]	 # tmp689,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp689
	.loc 2 213 20 is_stmt 1 view .LVU1411
	.loc 2 213 42 view .LVU1412
	jmp	.L78	 #
.LVL399:
.L519:
	.loc 2 204 20 discriminator 1 view .LVU1413
	.loc 2 204 20 discriminator 1 view .LVU1414
	.loc 2 204 20 discriminator 1 view .LVU1415
	.loc 2 204 20 view .LVU1416
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:204:     if(!tick(c)) { MARK_SPAN(c,204,210); goto cleanup; }
	.loc 2 204 20 is_stmt 0 discriminator 1 view .LVU1417
	movdqa	xmm0, XMMWORD PTR .LC41[rip]	 # tmp678,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp678
	.loc 2 204 20 is_stmt 1 view .LVU1418
	.loc 2 204 42 view .LVU1419
	jmp	.L78	 #
.LVL400:
.L409:
	.loc 2 204 42 is_stmt 0 view .LVU1420
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL401:
	.loc 2 204 42 view .LVU1421
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL402:
.L407:
	.loc 2 204 42 view .LVU1422
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
.LVL403:
	.loc 2 204 42 view .LVU1423
	mov	r13, QWORD PTR 104[rsp]	 # _1143, %sfp
	jmp	.L78	 #
.LVL404:
.L127:
	.loc 2 201 20 is_stmt 1 discriminator 1 view .LVU1424
	.loc 2 201 20 discriminator 1 view .LVU1425
	.loc 2 201 20 discriminator 1 view .LVU1426
	.loc 2 201 20 view .LVU1427
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:201:     if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
	.loc 2 201 20 is_stmt 0 discriminator 1 view .LVU1428
	movdqa	xmm0, XMMWORD PTR .LC40[rip]	 # tmp676,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp676
	.loc 2 201 20 is_stmt 1 view .LVU1429
	.loc 2 201 42 view .LVU1430
	jmp	.L78	 #
.LVL405:
.L130:
	.loc 2 214 5 view .LVU1431
.LBB581:
.LBI581:
	.loc 1 90 12 view .LVU1432
.LBB582:
	.loc 1 90 34 view .LVU1433
	.loc 1 90 54 view .LVU1434
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 58 is_stmt 0 view .LVU1435
	movzx	ecx, BYTE PTR 296[rsp]	 # r$8, MEM <unsigned char> [(struct Ref *)&r26 + 8B]
.LVL406:
	.loc 1 90 67 is_stmt 1 view .LVU1436
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 79 is_stmt 0 view .LVU1437
	xor	r9d, r9d	 #
.LBE582:
.LBE581:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:214:     put_ref(c,&s4,move_ref(&r26));
	.loc 2 214 5 discriminator 1 view .LVU1438
	mov	QWORD PTR 176[rsp], r8	 #, D.101731
	movq	rdx, xmm8	 #, tmp943
.LVL407:
	.loc 2 214 5 discriminator 1 view .LVU1439
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LVL408:
.LBB585:
.LBB583:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 79 view .LVU1440
	mov	QWORD PTR 288[rsp], r9	 # r26.buffer,
	.loc 1 90 86 is_stmt 1 view .LVU1441
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 111 is_stmt 0 view .LVU1442
	movzx	r9d, cl	 # D.101731, r$8
.LBE583:
.LBE585:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:214:     put_ref(c,&s4,move_ref(&r26));
	.loc 2 214 5 discriminator 1 view .LVU1443
	mov	rcx, rdi	 #, tmp944
.LVL409:
.LBB586:
.LBB584:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:90: static Ref move_ref(Ref *from) { PROFILE(ref_moves); Ref r=*from; from->buffer=NULL; from->owns=false; return r; }
	.loc 1 90 96 view .LVU1444
	mov	BYTE PTR 296[rsp], 0	 # r26.owns,
.LVL410:
	.loc 1 90 104 is_stmt 1 view .LVU1445
	.loc 1 90 104 is_stmt 0 view .LVU1446
.LBE584:
.LBE586:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:214:     put_ref(c,&s4,move_ref(&r26));
	.loc 2 214 5 discriminator 1 view .LVU1447
	mov	QWORD PTR 184[rsp], r9	 #, D.101731
	call	put_ref	 #
.LVL411:
	.loc 2 215 5 is_stmt 1 view .LVU1448
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:215:     if(c->fault) goto cleanup;
	.loc 2 215 7 is_stmt 0 view .LVU1449
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 216 5 is_stmt 1 view .LVU1450
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:216:     if(!tick(c)) { MARK_SPAN(c,227,228); goto cleanup; }
	.loc 2 216 9 is_stmt 0 view .LVU1451
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL412:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:216:     if(!tick(c)) { MARK_SPAN(c,227,228); goto cleanup; }
	.loc 2 216 7 discriminator 1 view .LVU1452
	test	al, al	 # tmp1052
	je	.L521	 #,
	.loc 2 217 5 is_stmt 1 view .LVU1453
	.loc 2 218 5 view .LVU1454
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:218:     if(c->fault) goto cleanup;
	.loc 2 218 7 is_stmt 0 view .LVU1455
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 219 5 is_stmt 1 view .LVU1456
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:219:     if(!tick(c)) { MARK_SPAN(c,215,218); goto cleanup; }
	.loc 2 219 9 is_stmt 0 view .LVU1457
	call	tick	 #
.LVL413:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:219:     if(!tick(c)) { MARK_SPAN(c,215,218); goto cleanup; }
	.loc 2 219 7 discriminator 1 view .LVU1458
	test	al, al	 # tmp1053
	je	.L522	 #,
	.loc 2 220 5 is_stmt 1 view .LVU1459
	.loc 2 221 5 view .LVU1460
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:221:     if(c->fault) goto cleanup;
	.loc 2 221 7 is_stmt 0 view .LVU1461
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 222 5 is_stmt 1 view .LVU1462
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:222:     if(!tick(c)) { MARK_SPAN(c,242,243); goto cleanup; }
	.loc 2 222 9 is_stmt 0 view .LVU1463
	call	tick	 #
.LVL414:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:222:     if(!tick(c)) { MARK_SPAN(c,242,243); goto cleanup; }
	.loc 2 222 7 discriminator 1 view .LVU1464
	test	al, al	 # tmp1054
	je	.L523	 #,
	.loc 2 223 5 is_stmt 1 view .LVU1465
	.loc 2 224 5 view .LVU1466
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:224:     if(c->fault) goto cleanup;
	.loc 2 224 7 is_stmt 0 view .LVU1467
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 225 5 is_stmt 1 view .LVU1468
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:225:     if(!tick(c)) { MARK_SPAN(c,249,255); goto cleanup; }
	.loc 2 225 9 is_stmt 0 view .LVU1469
	call	tick	 #
.LVL415:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:225:     if(!tick(c)) { MARK_SPAN(c,249,255); goto cleanup; }
	.loc 2 225 7 discriminator 1 view .LVU1470
	test	al, al	 # tmp1055
	jne	.L134	 #,
	.loc 2 225 20 is_stmt 1 discriminator 1 view .LVU1471
	.loc 2 225 20 discriminator 1 view .LVU1472
	.loc 2 225 20 discriminator 1 view .LVU1473
	.loc 2 225 20 view .LVU1474
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:225:     if(!tick(c)) { MARK_SPAN(c,249,255); goto cleanup; }
	.loc 2 225 20 is_stmt 0 discriminator 1 view .LVU1475
	movdqa	xmm0, XMMWORD PTR .LC46[rip]	 # tmp700,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp700
	.loc 2 225 20 is_stmt 1 view .LVU1476
	.loc 2 225 42 view .LVU1477
	jmp	.L78	 #
.L521:
	.loc 2 216 20 discriminator 1 view .LVU1478
	.loc 2 216 20 discriminator 1 view .LVU1479
	.loc 2 216 20 discriminator 1 view .LVU1480
	.loc 2 216 20 view .LVU1481
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:216:     if(!tick(c)) { MARK_SPAN(c,227,228); goto cleanup; }
	.loc 2 216 20 is_stmt 0 discriminator 1 view .LVU1482
	movdqa	xmm0, XMMWORD PTR .LC43[rip]	 # tmp694,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp694
	.loc 2 216 20 is_stmt 1 view .LVU1483
	.loc 2 216 42 view .LVU1484
	jmp	.L78	 #
.L134:
	.loc 2 226 5 view .LVU1485
.LVL416:
.LBB587:
.LBI587:
	.loc 1 91 12 view .LVU1486
.LBB588:
	.loc 1 91 35 view .LVU1487
	.loc 1 91 57 view .LVU1488
	.loc 1 91 74 view .LVU1489
	.loc 1 91 74 is_stmt 0 view .LVU1490
.LBE588:
.LBE587:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:226:     put_ref(c,&r29,borrow_ref(s1));
	.loc 2 226 5 discriminator 1 view .LVU1491
	mov	rax, QWORD PTR 384[rsp]	 # D.101730, s1.buffer
	xor	ecx, ecx	 #
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
	mov	QWORD PTR 184[rsp], rcx	 #,
	mov	rcx, rdi	 #, tmp944
	mov	QWORD PTR 176[rsp], rax	 #, D.101730
	lea	rax, 304[rsp]	 # tmp702,
	mov	rdx, rax	 #, tmp702
	mov	QWORD PTR 88[rsp], rax	 # %sfp, tmp702
	call	put_ref	 #
.LVL417:
	.loc 2 227 5 is_stmt 1 view .LVU1492
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:227:     if(c->fault) goto cleanup;
	.loc 2 227 7 is_stmt 0 view .LVU1493
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 228 5 is_stmt 1 view .LVU1494
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:228:     if(!tick(c)) { MARK_SPAN(c,245,248); goto cleanup; }
	.loc 2 228 9 is_stmt 0 view .LVU1495
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL418:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:228:     if(!tick(c)) { MARK_SPAN(c,245,248); goto cleanup; }
	.loc 2 228 7 discriminator 1 view .LVU1496
	test	al, al	 # tmp1056
	jne	.L135	 #,
	.loc 2 228 20 is_stmt 1 discriminator 1 view .LVU1497
	.loc 2 228 20 discriminator 1 view .LVU1498
	.loc 2 228 20 discriminator 1 view .LVU1499
	.loc 2 228 20 view .LVU1500
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:228:     if(!tick(c)) { MARK_SPAN(c,245,248); goto cleanup; }
	.loc 2 228 20 is_stmt 0 discriminator 1 view .LVU1501
	movdqa	xmm0, XMMWORD PTR .LC47[rip]	 # tmp705,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp705
	.loc 2 228 20 is_stmt 1 view .LVU1502
	.loc 2 228 42 view .LVU1503
	jmp	.L78	 #
.L523:
	.loc 2 222 20 discriminator 1 view .LVU1504
	.loc 2 222 20 discriminator 1 view .LVU1505
	.loc 2 222 20 discriminator 1 view .LVU1506
	.loc 2 222 20 view .LVU1507
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:222:     if(!tick(c)) { MARK_SPAN(c,242,243); goto cleanup; }
	.loc 2 222 20 is_stmt 0 discriminator 1 view .LVU1508
	movdqa	xmm0, XMMWORD PTR .LC45[rip]	 # tmp698,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp698
	.loc 2 222 20 is_stmt 1 view .LVU1509
	.loc 2 222 42 view .LVU1510
	jmp	.L78	 #
.L522:
	.loc 2 219 20 discriminator 1 view .LVU1511
	.loc 2 219 20 discriminator 1 view .LVU1512
	.loc 2 219 20 discriminator 1 view .LVU1513
	.loc 2 219 20 view .LVU1514
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:219:     if(!tick(c)) { MARK_SPAN(c,215,218); goto cleanup; }
	.loc 2 219 20 is_stmt 0 discriminator 1 view .LVU1515
	movdqa	xmm0, XMMWORD PTR .LC44[rip]	 # tmp696,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp696
	.loc 2 219 20 is_stmt 1 view .LVU1516
	.loc 2 219 42 view .LVU1517
	jmp	.L78	 #
.L135:
	.loc 2 229 5 view .LVU1518
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:229:     r30 = (int64_t)r29.buffer->len;
	.loc 2 229 30 is_stmt 0 view .LVU1519
	mov	rax, QWORD PTR 304[rsp]	 # r29.buffer, r29.buffer
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:230:     drop_ref(c,&r29);
	.loc 2 230 5 view .LVU1520
	mov	rdx, QWORD PTR 88[rsp]	 #, %sfp
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:229:     r30 = (int64_t)r29.buffer->len;
	.loc 2 229 9 view .LVU1521
	mov	rax, QWORD PTR 8[rax]	 # r30, _181->len
	mov	QWORD PTR 144[rsp], rax	 # %sfp, r30
.LVL419:
	.loc 2 230 5 is_stmt 1 view .LVU1522
	call	drop_ref	 #
.LVL420:
	.loc 2 231 5 view .LVU1523
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:231:     if(c->fault) goto cleanup;
	.loc 2 231 7 is_stmt 0 view .LVU1524
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 232 5 is_stmt 1 view .LVU1525
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:232:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 232 9 is_stmt 0 view .LVU1526
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL421:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:232:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 232 7 discriminator 1 view .LVU1527
	test	al, al	 # tmp1057
	je	.L138	 #,
	.loc 2 233 5 is_stmt 1 view .LVU1528
	.loc 2 234 5 view .LVU1529
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:234:     if(c->fault) goto cleanup;
	.loc 2 234 7 is_stmt 0 view .LVU1530
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 235 5 is_stmt 1 view .LVU1531
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:235:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 235 9 is_stmt 0 view .LVU1532
	call	tick	 #
.LVL422:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:235:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 235 7 discriminator 1 view .LVU1533
	test	al, al	 # tmp1058
	jne	.L219	 #,
.LVL423:
.L139:
	.loc 2 235 20 is_stmt 1 discriminator 1 view .LVU1534
	.loc 2 235 20 discriminator 1 view .LVU1535
	.loc 2 235 20 discriminator 1 view .LVU1536
	.loc 2 235 20 view .LVU1537
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:235:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 235 20 is_stmt 0 discriminator 1 view .LVU1538
	pxor	xmm0, xmm0	 # tmp712
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp712
	.loc 2 235 20 is_stmt 1 view .LVU1539
	.loc 2 235 38 view .LVU1540
	jmp	.L78	 #
.LVL424:
.L439:
	.loc 2 235 38 is_stmt 0 view .LVU1541
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL425:
.L138:
	.loc 2 232 20 is_stmt 1 discriminator 1 view .LVU1542
	.loc 2 232 20 discriminator 1 view .LVU1543
	.loc 2 232 20 discriminator 1 view .LVU1544
	.loc 2 232 20 view .LVU1545
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:232:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 232 20 is_stmt 0 discriminator 1 view .LVU1546
	movdqa	xmm0, XMMWORD PTR .LC48[rip]	 # tmp710,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp710
	.loc 2 232 20 is_stmt 1 view .LVU1547
	.loc 2 232 42 view .LVU1548
	jmp	.L78	 #
.LVL426:
.L219:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:233:     s6=r28;
	.loc 2 233 7 is_stmt 0 view .LVU1549
	xor	edx, edx	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:344:     MARK_SPAN(c,233,236);
	.loc 2 344 5 view .LVU1550
	mov	QWORD PTR 112[rsp], r12	 # %sfp, _1140
.LVL427:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:220:     s5=r27;
	.loc 2 220 7 view .LVU1551
	xor	eax, eax	 # s5
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:254:     MARK_SPAN(c,278,284);
	.loc 2 254 5 view .LVU1552
	movdqa	xmm14, XMMWORD PTR .LC49[rip]	 # tmp987,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:268:     MARK_SPAN(c,299,304);
	.loc 2 268 5 view .LVU1553
	movdqa	xmm13, XMMWORD PTR .LC52[rip]	 # tmp988,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:344:     MARK_SPAN(c,233,236);
	.loc 2 344 5 view .LVU1554
	mov	QWORD PTR 88[rsp], rbp	 # %sfp, _1147
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:233:     s6=r28;
	.loc 2 233 7 view .LVU1555
	mov	QWORD PTR 136[rsp], rdx	 # %sfp,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:310:     MARK_SPAN(c,327,330);
	.loc 2 310 5 view .LVU1556
	movdqa	xmm10, XMMWORD PTR .LC63[rip]	 # tmp989,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:344:     MARK_SPAN(c,233,236);
	.loc 2 344 5 view .LVU1557
	mov	QWORD PTR 96[rsp], rsi	 # %sfp, _1144
	mov	rbp, QWORD PTR 160[rsp]	 # D.101728, %sfp
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:323:     MARK_SPAN(c,379,384);
	.loc 2 323 5 view .LVU1558
	movdqa	xmm12, XMMWORD PTR .LC64[rip]	 # tmp990,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:344:     MARK_SPAN(c,233,236);
	.loc 2 344 5 view .LVU1559
	mov	rsi, QWORD PTR 152[rsp]	 # D.101729, %sfp
	mov	QWORD PTR 104[rsp], rbx	 # %sfp, _1141
	mov	rbx, rax	 # s5, s5
	movdqa	xmm11, XMMWORD PTR .LC48[rip]	 # tmp992,
.LVL428:
.L137:
	.loc 2 237 5 is_stmt 1 view .LVU1560
	.loc 2 238 5 view .LVU1561
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:238:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 238 9 is_stmt 0 view .LVU1562
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL429:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:238:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 238 7 discriminator 1 view .LVU1563
	test	al, al	 # tmp1059
	je	.L439	 #,
	.loc 2 239 5 is_stmt 1 view .LVU1564
.LVL430:
	.loc 2 240 5 view .LVU1565
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:240:     if(c->fault) goto cleanup;
	.loc 2 240 7 is_stmt 0 view .LVU1566
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L438	 #,
	.loc 2 241 5 is_stmt 1 view .LVU1567
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:241:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 241 9 is_stmt 0 view .LVU1568
	call	tick	 #
.LVL431:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:241:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 241 7 discriminator 1 view .LVU1569
	test	al, al	 # tmp1060
	je	.L439	 #,
	.loc 2 242 5 is_stmt 1 view .LVU1570
	.loc 2 243 5 view .LVU1571
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:243:     if(c->fault) goto cleanup;
	.loc 2 243 7 is_stmt 0 view .LVU1572
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L440	 #,
	.loc 2 244 5 is_stmt 1 view .LVU1573
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:244:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 244 9 is_stmt 0 view .LVU1574
	call	tick	 #
.LVL432:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:244:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 244 7 discriminator 1 view .LVU1575
	test	al, al	 # tmp1061
	je	.L495	 #,
	.loc 2 245 5 is_stmt 1 view .LVU1576
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:245:     if(r32) goto b5; else goto b6;
	.loc 2 245 7 is_stmt 0 view .LVU1577
	mov	rdx, QWORD PTR 136[rsp]	 # s6, %sfp
	cmp	QWORD PTR 144[rsp], rdx	 # %sfp, s6
	jle	.L140	 #,
	.loc 2 245 13 is_stmt 1 discriminator 1 view .LVU1578
.LDL4:
	.loc 2 246 5 view .LVU1579
	.loc 2 247 5 view .LVU1580
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:247:     if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
	.loc 2 247 9 is_stmt 0 view .LVU1581
	call	tick	 #
.LVL433:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:247:     if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
	.loc 2 247 7 discriminator 1 view .LVU1582
	test	al, al	 # tmp1062
	je	.L444	 #,
	.loc 2 248 5 is_stmt 1 view .LVU1583
.LVL434:
.LBB589:
.LBI589:
	.loc 1 91 12 view .LVU1584
.LBB590:
	.loc 1 91 35 view .LVU1585
	.loc 1 91 57 view .LVU1586
	.loc 1 91 74 view .LVU1587
	.loc 1 91 74 is_stmt 0 view .LVU1588
.LBE590:
.LBE589:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:248:     put_ref(c,&r33,borrow_ref(s1));
	.loc 2 248 5 discriminator 1 view .LVU1589
	mov	rax, QWORD PTR 384[rsp]	 # D.101729, s1.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LBB592:
.LBB591:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:91: static Ref borrow_ref(Ref from) { PROFILE(ref_borrows); from.owns=false; return from; }
	.loc 1 91 81 view .LVU1590
	xor	sil, sil	 # D.101729
.LVL435:
	.loc 1 91 81 view .LVU1591
.LBE591:
.LBE592:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:248:     put_ref(c,&r33,borrow_ref(s1));
	.loc 2 248 5 discriminator 1 view .LVU1592
	lea	rdx, 320[rsp]	 # tmp720,
	mov	QWORD PTR 184[rsp], rsi	 #, D.101729
	mov	QWORD PTR 176[rsp], rax	 #, D.101729
	call	put_ref	 #
.LVL436:
	.loc 2 249 5 is_stmt 1 view .LVU1593
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:249:     if(c->fault) goto cleanup;
	.loc 2 249 7 is_stmt 0 view .LVU1594
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L442	 #,
	.loc 2 250 5 is_stmt 1 view .LVU1595
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:250:     if(!tick(c)) { MARK_SPAN(c,285,286); goto cleanup; }
	.loc 2 250 9 is_stmt 0 view .LVU1596
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL437:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:250:     if(!tick(c)) { MARK_SPAN(c,285,286); goto cleanup; }
	.loc 2 250 7 discriminator 1 view .LVU1597
	test	al, al	 # tmp1064
	je	.L524	 #,
	.loc 2 251 5 is_stmt 1 view .LVU1598
.LVL438:
	.loc 2 252 5 view .LVU1599
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:252:     if(c->fault) goto cleanup;
	.loc 2 252 7 is_stmt 0 view .LVU1600
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L443	 #,
	.loc 2 253 5 is_stmt 1 view .LVU1601
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:253:     if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
	.loc 2 253 9 is_stmt 0 view .LVU1602
	call	tick	 #
.LVL439:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:253:     if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
	.loc 2 253 7 discriminator 1 view .LVU1603
	test	al, al	 # tmp1065
	je	.L444	 #,
	.loc 2 254 5 is_stmt 1 view .LVU1604
	.loc 2 254 5 view .LVU1605
	.loc 2 254 5 view .LVU1606
	.loc 2 254 5 view .LVU1607
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:255:     r35 = get_i64(c,r33,r34);
	.loc 2 255 11 is_stmt 0 view .LVU1608
	mov	r8, QWORD PTR 136[rsp]	 #, %sfp
	mov	rdx, QWORD PTR 320[rsp]	 #, MEM[(struct Buffer * *)&r33]
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:254:     MARK_SPAN(c,278,284);
	.loc 2 254 5 view .LVU1609
	movups	XMMWORD PTR 456[rsp], xmm14	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp987
	.loc 2 254 5 is_stmt 1 view .LVU1610
	.loc 2 255 5 view .LVU1611
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:255:     r35 = get_i64(c,r33,r34);
	.loc 2 255 11 is_stmt 0 view .LVU1612
	call	get_i64.isra.0	 #
.LVL440:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:256:     drop_ref(c,&r33);
	.loc 2 256 5 view .LVU1613
	lea	rdx, 320[rsp]	 # tmp728,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:255:     r35 = get_i64(c,r33,r34);
	.loc 2 255 11 view .LVU1614
	mov	r12, rax	 # r35, tmp1066
.LVL441:
	.loc 2 256 5 is_stmt 1 view .LVU1615
	call	drop_ref	 #
.LVL442:
	.loc 2 257 5 view .LVU1616
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:257:     if(c->fault) goto cleanup;
	.loc 2 257 7 is_stmt 0 view .LVU1617
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L445	 #,
	.loc 2 258 5 is_stmt 1 view .LVU1618
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:258:     if(!tick(c)) { MARK_SPAN(c,266,269); goto cleanup; }
	.loc 2 258 9 is_stmt 0 view .LVU1619
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL443:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:258:     if(!tick(c)) { MARK_SPAN(c,266,269); goto cleanup; }
	.loc 2 258 7 discriminator 1 view .LVU1620
	test	al, al	 # tmp1067
	je	.L525	 #,
	.loc 2 259 5 is_stmt 1 view .LVU1621
.LVL444:
	.loc 2 260 5 view .LVU1622
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:260:     if(c->fault) goto cleanup;
	.loc 2 260 7 is_stmt 0 view .LVU1623
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L446	 #,
	.loc 2 261 5 is_stmt 1 view .LVU1624
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:261:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 261 9 is_stmt 0 view .LVU1625
	call	tick	 #
.LVL445:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:261:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 261 7 discriminator 1 view .LVU1626
	test	al, al	 # tmp1068
	je	.L149	 #,
	.loc 2 262 5 is_stmt 1 view .LVU1627
.LVL446:
	.loc 2 263 5 view .LVU1628
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:263:     if(c->fault) goto cleanup;
	.loc 2 263 7 is_stmt 0 view .LVU1629
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L447	 #,
	.loc 2 264 5 is_stmt 1 view .LVU1630
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:264:     if(!tick(c)) { MARK_SPAN(c,307,308); goto cleanup; }
	.loc 2 264 9 is_stmt 0 view .LVU1631
	call	tick	 #
.LVL447:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:264:     if(!tick(c)) { MARK_SPAN(c,307,308); goto cleanup; }
	.loc 2 264 7 discriminator 1 view .LVU1632
	test	al, al	 # tmp1069
	je	.L526	 #,
	.loc 2 265 5 is_stmt 1 view .LVU1633
.LVL448:
	.loc 2 266 5 view .LVU1634
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:266:     if(c->fault) goto cleanup;
	.loc 2 266 7 is_stmt 0 view .LVU1635
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L448	 #,
	.loc 2 267 5 is_stmt 1 view .LVU1636
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:267:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 267 9 is_stmt 0 view .LVU1637
	call	tick	 #
.LVL449:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:267:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 267 7 discriminator 1 view .LVU1638
	test	al, al	 # tmp1070
	je	.L149	 #,
	.loc 2 268 5 is_stmt 1 view .LVU1639
	.loc 2 268 5 view .LVU1640
	.loc 2 268 5 view .LVU1641
	.loc 2 268 5 view .LVU1642
.LBB593:
.LBB594:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:121:     return remainder ? a%b : a/b;
	.loc 1 121 28 is_stmt 0 discriminator 1 view .LVU1643
	mov	rax, r12	 # tmp739, r35
	mov	ecx, 3	 # tmp740,
.LBE594:
.LBE593:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:268:     MARK_SPAN(c,299,304);
	.loc 2 268 5 view .LVU1644
	movups	XMMWORD PTR 456[rsp], xmm13	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp988
	.loc 2 268 5 is_stmt 1 view .LVU1645
	.loc 2 269 5 view .LVU1646
.LVL450:
.LBB596:
.LBI593:
	.loc 1 118 16 view .LVU1647
.LBB595:
	.loc 1 119 5 view .LVU1648
	.loc 1 120 5 view .LVU1649
	.loc 1 121 5 view .LVU1650
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:121:     return remainder ? a%b : a/b;
	.loc 1 121 28 is_stmt 0 discriminator 1 view .LVU1651
	cqo
	idiv	rcx	 # tmp740
.LVL451:
	.loc 1 121 28 discriminator 1 view .LVU1652
.LBE595:
.LBE596:
	.loc 2 270 5 is_stmt 1 view .LVU1653
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:270:     if(c->fault) goto cleanup;
	.loc 2 270 7 is_stmt 0 view .LVU1654
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L449	 #,
	.loc 2 271 5 is_stmt 1 view .LVU1655
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:271:     if(!tick(c)) { MARK_SPAN(c,312,313); goto cleanup; }
	.loc 2 271 9 is_stmt 0 view .LVU1656
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL452:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:271:     if(!tick(c)) { MARK_SPAN(c,312,313); goto cleanup; }
	.loc 2 271 7 discriminator 1 view .LVU1657
	test	al, al	 # tmp1071
	je	.L527	 #,
	.loc 2 272 5 is_stmt 1 view .LVU1658
	.loc 2 273 5 view .LVU1659
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:273:     if(c->fault) goto cleanup;
	.loc 2 273 7 is_stmt 0 view .LVU1660
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L450	 #,
	.loc 2 274 5 is_stmt 1 view .LVU1661
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:274:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 274 9 is_stmt 0 view .LVU1662
	call	tick	 #
.LVL453:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:274:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 274 7 discriminator 1 view .LVU1663
	test	al, al	 # tmp1072
	je	.L451	 #,
	.loc 2 275 5 is_stmt 1 view .LVU1664
.LVL454:
	.loc 2 276 5 view .LVU1665
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:276:     if(c->fault) goto cleanup;
	.loc 2 276 7 is_stmt 0 view .LVU1666
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L452	 #,
	.loc 2 277 5 is_stmt 1 view .LVU1667
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:277:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 277 9 is_stmt 0 view .LVU1668
	call	tick	 #
.LVL455:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:277:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 277 7 discriminator 1 view .LVU1669
	test	al, al	 # tmp1073
	je	.L495	 #,
	.loc 2 278 5 is_stmt 1 view .LVU1670
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:278:     if(r40) goto b7; else goto b8;
	.loc 2 278 7 is_stmt 0 view .LVU1671
	test	rdx, rdx	 # iftmp.10_372
	jne	.L496	 #,
	.loc 2 278 13 is_stmt 1 discriminator 1 view .LVU1672
.LDL5:
	.loc 2 299 5 view .LVU1673
	.loc 2 300 5 view .LVU1674
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:300:     if(!tick(c)) { MARK_SPAN(c,331,334); goto cleanup; }
	.loc 2 300 9 is_stmt 0 view .LVU1675
	call	tick	 #
.LVL456:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:300:     if(!tick(c)) { MARK_SPAN(c,331,334); goto cleanup; }
	.loc 2 300 7 discriminator 1 view .LVU1676
	test	al, al	 # tmp1074
	je	.L528	 #,
	.loc 2 301 5 is_stmt 1 view .LVU1677
.LVL457:
.LBB597:
.LBI597:
	.loc 1 91 12 view .LVU1678
.LBB598:
	.loc 1 91 35 view .LVU1679
	.loc 1 91 57 view .LVU1680
	.loc 1 91 74 view .LVU1681
	.loc 1 91 74 is_stmt 0 view .LVU1682
.LBE598:
.LBE597:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:301:     put_ref(c,&r41,borrow_ref(s4));
	.loc 2 301 5 discriminator 1 view .LVU1683
	mov	rax, QWORD PTR 400[rsp]	 # D.101728, s4.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LBB600:
.LBB599:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:91: static Ref borrow_ref(Ref from) { PROFILE(ref_borrows); from.owns=false; return from; }
	.loc 1 91 81 view .LVU1684
	xor	bpl, bpl	 # D.101728
.LVL458:
	.loc 1 91 81 view .LVU1685
.LBE599:
.LBE600:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:301:     put_ref(c,&r41,borrow_ref(s4));
	.loc 2 301 5 discriminator 1 view .LVU1686
	lea	rdx, 336[rsp]	 # tmp761,
.LVL459:
	.loc 2 301 5 discriminator 1 view .LVU1687
	mov	QWORD PTR 184[rsp], rbp	 #, D.101728
	mov	QWORD PTR 176[rsp], rax	 #, D.101728
	call	put_ref	 #
.LVL460:
	.loc 2 302 5 is_stmt 1 view .LVU1688
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:302:     if(c->fault) goto cleanup;
	.loc 2 302 7 is_stmt 0 view .LVU1689
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L454	 #,
	.loc 2 303 5 is_stmt 1 view .LVU1690
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:303:     if(!tick(c)) { MARK_SPAN(c,345,350); goto cleanup; }
	.loc 2 303 9 is_stmt 0 view .LVU1691
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL461:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:303:     if(!tick(c)) { MARK_SPAN(c,345,350); goto cleanup; }
	.loc 2 303 7 discriminator 1 view .LVU1692
	test	al, al	 # tmp1082
	je	.L529	 #,
	.loc 2 304 5 is_stmt 1 view .LVU1693
.LVL462:
	.loc 2 305 5 view .LVU1694
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:305:     if(c->fault) goto cleanup;
	.loc 2 305 7 is_stmt 0 view .LVU1695
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L455	 #,
	.loc 2 306 5 is_stmt 1 view .LVU1696
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:306:     if(!tick(c)) { MARK_SPAN(c,352,357); goto cleanup; }
	.loc 2 306 9 is_stmt 0 view .LVU1697
	call	tick	 #
.LVL463:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:306:     if(!tick(c)) { MARK_SPAN(c,352,357); goto cleanup; }
	.loc 2 306 7 discriminator 1 view .LVU1698
	test	al, al	 # tmp1083
	je	.L530	 #,
	.loc 2 307 5 is_stmt 1 view .LVU1699
.LVL464:
	.loc 2 308 5 view .LVU1700
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:308:     if(c->fault) goto cleanup;
	.loc 2 308 7 is_stmt 0 view .LVU1701
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L456	 #,
	.loc 2 309 5 is_stmt 1 view .LVU1702
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:309:     if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
	.loc 2 309 9 is_stmt 0 view .LVU1703
	call	tick	 #
.LVL465:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:309:     if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
	.loc 2 309 7 discriminator 1 view .LVU1704
	test	al, al	 # tmp1084
	je	.L531	 #,
	.loc 2 310 5 is_stmt 1 view .LVU1705
	.loc 2 310 5 view .LVU1706
	.loc 2 310 5 view .LVU1707
	.loc 2 310 5 view .LVU1708
	mov	rax, QWORD PTR 336[rsp]	 # _330, MEM[(struct Buffer * *)&r41]
	movdqa	xmm9, xmm10	 # tmp945, tmp989
	movups	XMMWORD PTR 456[rsp], xmm10	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp989
	.loc 2 310 5 view .LVU1709
	.loc 2 311 5 view .LVU1710
.LVL466:
.LBB601:
.LBI601:
	.loc 1 127 13 view .LVU1711
.LBB602:
	.loc 1 127 69 view .LVU1712
.LBB603:
.LBI603:
	.loc 1 123 13 view .LVU1713
.LBB604:
	.loc 1 124 5 view .LVU1714
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:124:     if (index<0 || (uint64_t)index>=r.buffer->len) {fail(c,"E_BOUNDS");return false;} return true;
	.loc 1 124 8 is_stmt 0 view .LVU1715
	test	rbx, rbx	 # s5
	js	.L164	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:124:     if (index<0 || (uint64_t)index>=r.buffer->len) {fail(c,"E_BOUNDS");return false;} return true;
	.loc 1 124 17 discriminator 2 view .LVU1716
	cmp	rbx, QWORD PTR 8[rax]	 # s5, _330->len
	jnb	.L164	 #,
.LVL467:
	.loc 1 124 17 discriminator 2 view .LVU1717
.LBE604:
.LBE603:
	.loc 1 127 93 is_stmt 1 discriminator 1 view .LVU1718
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:127: static void set_i64(Context *c,Ref r,int64_t index,int64_t value) { if(index_ok(c,r,index)) r.buffer->data[index]=value; }
	.loc 1 127 114 is_stmt 0 discriminator 1 view .LVU1719
	mov	rax, QWORD PTR [rax]	 # _330->data, _330->data
.LVL468:
	.loc 1 127 114 discriminator 1 view .LVU1720
	mov	QWORD PTR [rax+rbx*8], r12	 # *_382, r35
.L166:
.LVL469:
	.loc 1 127 114 discriminator 1 view .LVU1721
.LBE602:
.LBE601:
	.loc 2 312 5 is_stmt 1 view .LVU1722
	lea	rdx, 336[rsp]	 # tmp772,
	mov	rcx, rdi	 #, tmp944
	call	drop_ref	 #
.LVL470:
	.loc 2 313 5 view .LVU1723
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:313:     if(c->fault) goto cleanup;
	.loc 2 313 7 is_stmt 0 view .LVU1724
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L457	 #,
	.loc 2 314 5 is_stmt 1 view .LVU1725
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:314:     if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
	.loc 2 314 9 is_stmt 0 view .LVU1726
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL471:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:314:     if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
	.loc 2 314 7 discriminator 1 view .LVU1727
	test	al, al	 # tmp1085
	je	.L458	 #,
	.loc 2 315 5 is_stmt 1 view .LVU1728
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:315:     if(c->fault) goto cleanup;
	.loc 2 315 7 is_stmt 0 view .LVU1729
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L459	 #,
	.loc 2 316 5 is_stmt 1 view .LVU1730
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:316:     if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
	.loc 2 316 9 is_stmt 0 view .LVU1731
	call	tick	 #
.LVL472:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:316:     if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
	.loc 2 316 7 discriminator 1 view .LVU1732
	test	al, al	 # tmp1086
	je	.L170	 #,
	.loc 2 317 5 is_stmt 1 view .LVU1733
.LVL473:
	.loc 2 318 5 view .LVU1734
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:318:     if(c->fault) goto cleanup;
	.loc 2 318 7 is_stmt 0 view .LVU1735
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L460	 #,
	.loc 2 319 5 is_stmt 1 view .LVU1736
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:319:     if(!tick(c)) { MARK_SPAN(c,387,388); goto cleanup; }
	.loc 2 319 9 is_stmt 0 view .LVU1737
	call	tick	 #
.LVL474:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:319:     if(!tick(c)) { MARK_SPAN(c,387,388); goto cleanup; }
	.loc 2 319 7 discriminator 1 view .LVU1738
	test	al, al	 # tmp1087
	je	.L532	 #,
	.loc 2 320 5 is_stmt 1 view .LVU1739
.LVL475:
	.loc 2 321 5 view .LVU1740
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:321:     if(c->fault) goto cleanup;
	.loc 2 321 7 is_stmt 0 view .LVU1741
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L461	 #,
	.loc 2 322 5 is_stmt 1 view .LVU1742
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:322:     if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
	.loc 2 322 9 is_stmt 0 view .LVU1743
	call	tick	 #
.LVL476:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:322:     if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
	.loc 2 322 7 discriminator 1 view .LVU1744
	test	al, al	 # tmp1088
	je	.L170	 #,
	.loc 2 323 5 is_stmt 1 view .LVU1745
	.loc 2 323 5 view .LVU1746
	.loc 2 323 5 view .LVU1747
	.loc 2 323 5 view .LVU1748
	movups	XMMWORD PTR 456[rsp], xmm12	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp990
	.loc 2 323 5 view .LVU1749
	.loc 2 324 5 view .LVU1750
.LVL477:
.LBB612:
.LBI612:
	.loc 1 109 16 view .LVU1751
.LBB613:
	.loc 1 110 5 view .LVU1752
	.loc 1 110 18 view .LVU1753
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 is_stmt 0 view .LVU1754
	mov	rax, rbx	 # s5, s5
	add	rax, 1	 # s5,
.LVL478:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 discriminator 1 view .LVU1755
	mov	rbx, rax	 # s5, tmp781
.LVL479:
.LBB614:
.LBB615:
.LBB616:
.LBB617:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 56 view .LVU1756
	mov	rax, QWORD PTR 448[rsp]	 # pretmp_411, c.fault
.LVL480:
	.loc 1 53 56 view .LVU1757
.LBE617:
.LBE616:
.LBE615:
.LBE614:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 21 discriminator 1 view .LVU1758
	jno	.L173	 #,
.LBB624:
.LBB622:
.LBB620:
.LBB618:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 view .LVU1759
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
.LVL481:
	.loc 1 53 53 view .LVU1760
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL482:
	.loc 1 53 53 view .LVU1761
.LBE618:
.LBE620:
.LBE622:
.LBI614:
	.loc 1 109 16 is_stmt 1 view .LVU1762
.LBB623:
	.loc 1 110 56 discriminator 1 view .LVU1763
.LBB621:
.LBI616:
	.loc 1 53 13 view .LVU1764
.LBB619:
	.loc 1 53 50 view .LVU1765
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU1766
	test	rax, rax	 # pretmp_411
	jne	.L78	 #,
	jmp	.L115	 #
.LVL483:
.L173:
	.loc 1 53 53 view .LVU1767
.LBE619:
.LBE621:
.LBE623:
.LBE624:
	.loc 1 110 78 is_stmt 1 discriminator 3 view .LVU1768
	.loc 1 110 78 is_stmt 0 discriminator 3 view .LVU1769
.LBE613:
.LBE612:
	.loc 2 325 5 is_stmt 1 view .LVU1770
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:325:     if(c->fault) goto cleanup;
	.loc 2 325 7 is_stmt 0 view .LVU1771
	test	rax, rax	 # pretmp_411
	jne	.L462	 #,
	.loc 2 326 5 is_stmt 1 view .LVU1772
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:326:     if(!tick(c)) { MARK_SPAN(c,371,376); goto cleanup; }
	.loc 2 326 9 is_stmt 0 view .LVU1773
	call	tick	 #
.LVL484:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:326:     if(!tick(c)) { MARK_SPAN(c,371,376); goto cleanup; }
	.loc 2 326 7 discriminator 1 view .LVU1774
	test	al, al	 # tmp1089
	je	.L533	 #,
	.loc 2 327 5 is_stmt 1 view .LVU1775
	.loc 2 328 5 view .LVU1776
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:328:     if(c->fault) goto cleanup;
	.loc 2 328 7 is_stmt 0 view .LVU1777
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L463	 #,
.LVL485:
.L496:
	.loc 2 329 5 is_stmt 1 view .LVU1778
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:329:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 329 9 is_stmt 0 view .LVU1779
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL486:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:329:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 329 7 discriminator 1 view .LVU1780
	test	al, al	 # tmp1090
	je	.L495	 #,
.L154:
	.loc 2 334 5 is_stmt 1 view .LVU1781
	.loc 2 335 5 view .LVU1782
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:335:     if(!tick(c)) { MARK_SPAN(c,296,298); goto cleanup; }
	.loc 2 335 9 is_stmt 0 view .LVU1783
	call	tick	 #
.LVL487:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:335:     if(!tick(c)) { MARK_SPAN(c,296,298); goto cleanup; }
	.loc 2 335 7 discriminator 1 view .LVU1784
	test	al, al	 # tmp1091
	je	.L534	 #,
	.loc 2 336 5 is_stmt 1 view .LVU1785
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:336:     if(c->fault) goto cleanup;
	.loc 2 336 7 is_stmt 0 view .LVU1786
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L465	 #,
	.loc 2 337 5 is_stmt 1 view .LVU1787
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:337:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 337 9 is_stmt 0 view .LVU1788
	call	tick	 #
.LVL488:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:337:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 337 7 discriminator 1 view .LVU1789
	test	al, al	 # tmp1092
	je	.L177	 #,
	.loc 2 338 5 is_stmt 1 view .LVU1790
.LVL489:
	.loc 2 339 5 view .LVU1791
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:339:     if(c->fault) goto cleanup;
	.loc 2 339 7 is_stmt 0 view .LVU1792
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L466	 #,
	.loc 2 340 5 is_stmt 1 view .LVU1793
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:340:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 340 9 is_stmt 0 view .LVU1794
	call	tick	 #
.LVL490:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:340:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 340 7 discriminator 1 view .LVU1795
	test	al, al	 # tmp1093
	je	.L177	 #,
	.loc 2 341 5 is_stmt 1 view .LVU1796
.LVL491:
	.loc 2 342 5 view .LVU1797
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:342:     if(c->fault) goto cleanup;
	.loc 2 342 7 is_stmt 0 view .LVU1798
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L467	 #,
	.loc 2 343 5 is_stmt 1 view .LVU1799
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:343:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 343 9 is_stmt 0 view .LVU1800
	call	tick	 #
.LVL492:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:343:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 343 7 discriminator 1 view .LVU1801
	test	al, al	 # tmp1094
	je	.L177	 #,
	.loc 2 344 5 is_stmt 1 view .LVU1802
	.loc 2 344 5 view .LVU1803
	.loc 2 344 5 view .LVU1804
	.loc 2 344 5 view .LVU1805
.LBB625:
.LBB626:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 is_stmt 0 view .LVU1806
	add	QWORD PTR 136[rsp], 1	 # %sfp,
.LVL493:
	.loc 1 110 22 view .LVU1807
.LBE626:
.LBE625:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:346:     if(c->fault) goto cleanup;
	.loc 2 346 7 view .LVU1808
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:344:     MARK_SPAN(c,233,236);
	.loc 2 344 5 view .LVU1809
	movups	XMMWORD PTR 456[rsp], xmm11	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp992
	.loc 2 344 5 is_stmt 1 view .LVU1810
	.loc 2 345 5 view .LVU1811
.LVL494:
.LBB628:
.LBI625:
	.loc 1 109 16 view .LVU1812
.LBB627:
	.loc 1 110 5 view .LVU1813
	.loc 1 110 18 view .LVU1814
	.loc 1 110 78 discriminator 3 view .LVU1815
	.loc 1 110 78 is_stmt 0 discriminator 3 view .LVU1816
.LBE627:
.LBE628:
	.loc 2 346 5 is_stmt 1 view .LVU1817
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:346:     if(c->fault) goto cleanup;
	.loc 2 346 7 is_stmt 0 view .LVU1818
	jne	.L468	 #,
	.loc 2 347 5 is_stmt 1 view .LVU1819
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:347:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 347 9 is_stmt 0 view .LVU1820
	call	tick	 #
.LVL495:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:347:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 347 7 discriminator 1 view .LVU1821
	test	al, al	 # tmp1095
	je	.L469	 #,
	.loc 2 348 5 is_stmt 1 view .LVU1822
.LVL496:
	.loc 2 349 5 view .LVU1823
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:349:     if(c->fault) goto cleanup;
	.loc 2 349 7 is_stmt 0 view .LVU1824
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L470	 #,
	.loc 2 350 5 is_stmt 1 view .LVU1825
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:350:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 350 9 is_stmt 0 view .LVU1826
	call	tick	 #
.LVL497:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:350:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 350 7 discriminator 1 view .LVU1827
	test	al, al	 # tmp1096
	jne	.L137	 #,
.LVL498:
.L495:
	.loc 2 350 7 discriminator 1 view .LVU1828
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	jmp	.L139	 #
.LVL499:
.L470:
	.loc 2 350 7 discriminator 1 view .LVU1829
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL500:
	.loc 2 350 7 discriminator 1 view .LVU1830
	jmp	.L78	 #
.LVL501:
.L469:
	.loc 2 350 7 discriminator 1 view .LVU1831
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL502:
	.loc 2 350 7 discriminator 1 view .LVU1832
	jmp	.L78	 #
.LVL503:
.L468:
	.loc 2 350 7 discriminator 1 view .LVU1833
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL504:
	.loc 2 350 7 discriminator 1 view .LVU1834
	jmp	.L78	 #
.LVL505:
.L467:
	.loc 2 350 7 discriminator 1 view .LVU1835
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL506:
	.loc 2 350 7 discriminator 1 view .LVU1836
	jmp	.L78	 #
.LVL507:
.L466:
	.loc 2 350 7 discriminator 1 view .LVU1837
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL508:
	.loc 2 350 7 discriminator 1 view .LVU1838
	jmp	.L78	 #
.LVL509:
.L177:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:337:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 337 20 discriminator 1 view .LVU1839
	movdqa	xmm0, XMMWORD PTR .LC48[rip]	 # tmp788,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL510:
	.loc 2 337 20 is_stmt 1 discriminator 1 view .LVU1840
	.loc 2 337 20 discriminator 1 view .LVU1841
	.loc 2 337 20 discriminator 1 view .LVU1842
	.loc 2 337 20 view .LVU1843
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:337:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 337 20 is_stmt 0 discriminator 1 view .LVU1844
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp788
	.loc 2 337 20 is_stmt 1 view .LVU1845
	.loc 2 337 42 view .LVU1846
	jmp	.L78	 #
.LVL511:
.L465:
	.loc 2 337 42 is_stmt 0 view .LVU1847
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL512:
	.loc 2 337 42 view .LVU1848
	jmp	.L78	 #
.LVL513:
.L534:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:335:     if(!tick(c)) { MARK_SPAN(c,296,298); goto cleanup; }
	.loc 2 335 20 discriminator 1 view .LVU1849
	movdqa	xmm0, XMMWORD PTR .LC67[rip]	 # tmp786,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL514:
	.loc 2 335 20 is_stmt 1 discriminator 1 view .LVU1850
	.loc 2 335 20 discriminator 1 view .LVU1851
	.loc 2 335 20 discriminator 1 view .LVU1852
	.loc 2 335 20 view .LVU1853
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:335:     if(!tick(c)) { MARK_SPAN(c,296,298); goto cleanup; }
	.loc 2 335 20 is_stmt 0 discriminator 1 view .LVU1854
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp786
	.loc 2 335 20 is_stmt 1 view .LVU1855
	.loc 2 335 42 view .LVU1856
	jmp	.L78	 #
.LVL515:
.L463:
	.loc 2 335 42 is_stmt 0 view .LVU1857
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
.LVL516:
	.loc 2 335 42 view .LVU1858
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL517:
	.loc 2 335 42 view .LVU1859
	jmp	.L78	 #
.LVL518:
.L533:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:326:     if(!tick(c)) { MARK_SPAN(c,371,376); goto cleanup; }
	.loc 2 326 20 discriminator 1 view .LVU1860
	movdqa	xmm0, XMMWORD PTR .LC66[rip]	 # tmp783,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
.LVL519:
	.loc 2 326 20 discriminator 1 view .LVU1861
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL520:
	.loc 2 326 20 is_stmt 1 discriminator 1 view .LVU1862
	.loc 2 326 20 discriminator 1 view .LVU1863
	.loc 2 326 20 discriminator 1 view .LVU1864
	.loc 2 326 20 view .LVU1865
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:326:     if(!tick(c)) { MARK_SPAN(c,371,376); goto cleanup; }
	.loc 2 326 20 is_stmt 0 discriminator 1 view .LVU1866
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp783
	.loc 2 326 20 is_stmt 1 view .LVU1867
	.loc 2 326 42 view .LVU1868
	jmp	.L78	 #
.LVL521:
.L462:
	.loc 2 326 42 is_stmt 0 view .LVU1869
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
.LVL522:
	.loc 2 326 42 view .LVU1870
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL523:
	.loc 2 326 42 view .LVU1871
	jmp	.L78	 #
.LVL524:
.L461:
	.loc 2 326 42 view .LVU1872
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL525:
	.loc 2 326 42 view .LVU1873
	jmp	.L78	 #
.LVL526:
.L532:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:319:     if(!tick(c)) { MARK_SPAN(c,387,388); goto cleanup; }
	.loc 2 319 20 discriminator 1 view .LVU1874
	movdqa	xmm0, XMMWORD PTR .LC65[rip]	 # tmp778,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL527:
	.loc 2 319 20 is_stmt 1 discriminator 1 view .LVU1875
	.loc 2 319 20 discriminator 1 view .LVU1876
	.loc 2 319 20 discriminator 1 view .LVU1877
	.loc 2 319 20 view .LVU1878
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:319:     if(!tick(c)) { MARK_SPAN(c,387,388); goto cleanup; }
	.loc 2 319 20 is_stmt 0 discriminator 1 view .LVU1879
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp778
	.loc 2 319 20 is_stmt 1 view .LVU1880
	.loc 2 319 42 view .LVU1881
	jmp	.L78	 #
.LVL528:
.L460:
	.loc 2 319 42 is_stmt 0 view .LVU1882
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL529:
	.loc 2 319 42 view .LVU1883
	jmp	.L78	 #
.LVL530:
.L170:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:316:     if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
	.loc 2 316 20 discriminator 1 view .LVU1884
	movdqa	xmm0, XMMWORD PTR .LC64[rip]	 # tmp776,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL531:
	.loc 2 316 20 is_stmt 1 discriminator 1 view .LVU1885
	.loc 2 316 20 discriminator 1 view .LVU1886
	.loc 2 316 20 discriminator 1 view .LVU1887
	.loc 2 316 20 view .LVU1888
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:316:     if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
	.loc 2 316 20 is_stmt 0 discriminator 1 view .LVU1889
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp776
	.loc 2 316 20 is_stmt 1 view .LVU1890
	.loc 2 316 42 view .LVU1891
	jmp	.L78	 #
.LVL532:
.L459:
	.loc 2 316 42 is_stmt 0 view .LVU1892
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL533:
	.loc 2 316 42 view .LVU1893
	jmp	.L78	 #
.LVL534:
.L458:
	.loc 2 316 42 view .LVU1894
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL535:
.L167:
	.loc 2 309 20 is_stmt 1 discriminator 1 view .LVU1895
	.loc 2 309 20 discriminator 1 view .LVU1896
	.loc 2 309 20 discriminator 1 view .LVU1897
	.loc 2 309 20 view .LVU1898
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:309:     if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
	.loc 2 309 20 is_stmt 0 discriminator 1 view .LVU1899
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp945
	.loc 2 309 20 is_stmt 1 view .LVU1900
	.loc 2 309 42 view .LVU1901
	jmp	.L78	 #
.LVL536:
.L457:
	.loc 2 309 42 is_stmt 0 view .LVU1902
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL537:
	.loc 2 309 42 view .LVU1903
	jmp	.L78	 #
.LVL538:
.L164:
.LBB629:
.LBB611:
.LBB610:
.LBB609:
.LBB605:
.LBI605:
	.loc 1 123 13 is_stmt 1 view .LVU1904
.LBB606:
	.loc 1 124 53 discriminator 3 view .LVU1905
.LBB607:
.LBI607:
	.loc 1 53 13 view .LVU1906
.LBB608:
	.loc 1 53 50 view .LVU1907
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU1908
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L166	 #,
	.loc 1 53 65 is_stmt 1 discriminator 1 view .LVU1909
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 73 is_stmt 0 discriminator 1 view .LVU1910
	lea	rax, .LC7[rip]	 # tmp1255,
.LVL539:
	.loc 1 53 73 discriminator 1 view .LVU1911
	mov	QWORD PTR 448[rsp], rax	 # c.fault, tmp1255
	jmp	.L166	 #
.LVL540:
.L531:
	.loc 1 53 73 discriminator 1 view .LVU1912
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL541:
	.loc 1 53 73 discriminator 1 view .LVU1913
	movdqa	xmm9, XMMWORD PTR .LC63[rip]	 # tmp945,
	jmp	.L167	 #
.LVL542:
.L456:
	.loc 1 53 73 discriminator 1 view .LVU1914
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL543:
	.loc 1 53 73 discriminator 1 view .LVU1915
	jmp	.L78	 #
.LVL544:
.L530:
	.loc 1 53 73 discriminator 1 view .LVU1916
.LBE608:
.LBE607:
.LBE606:
.LBE605:
.LBE609:
.LBE610:
.LBE611:
.LBE629:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:306:     if(!tick(c)) { MARK_SPAN(c,352,357); goto cleanup; }
	.loc 2 306 20 discriminator 1 view .LVU1917
	movdqa	xmm0, XMMWORD PTR .LC62[rip]	 # tmp766,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL545:
	.loc 2 306 20 is_stmt 1 discriminator 1 view .LVU1918
	.loc 2 306 20 discriminator 1 view .LVU1919
	.loc 2 306 20 discriminator 1 view .LVU1920
	.loc 2 306 20 view .LVU1921
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:306:     if(!tick(c)) { MARK_SPAN(c,352,357); goto cleanup; }
	.loc 2 306 20 is_stmt 0 discriminator 1 view .LVU1922
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp766
	.loc 2 306 20 is_stmt 1 view .LVU1923
	.loc 2 306 42 view .LVU1924
	jmp	.L78	 #
.LVL546:
.L455:
	.loc 2 306 42 is_stmt 0 view .LVU1925
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL547:
	.loc 2 306 42 view .LVU1926
	jmp	.L78	 #
.LVL548:
.L529:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:303:     if(!tick(c)) { MARK_SPAN(c,345,350); goto cleanup; }
	.loc 2 303 20 discriminator 1 view .LVU1927
	movdqa	xmm0, XMMWORD PTR .LC61[rip]	 # tmp764,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL549:
	.loc 2 303 20 is_stmt 1 discriminator 1 view .LVU1928
	.loc 2 303 20 discriminator 1 view .LVU1929
	.loc 2 303 20 discriminator 1 view .LVU1930
	.loc 2 303 20 view .LVU1931
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:303:     if(!tick(c)) { MARK_SPAN(c,345,350); goto cleanup; }
	.loc 2 303 20 is_stmt 0 discriminator 1 view .LVU1932
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp764
	.loc 2 303 20 is_stmt 1 view .LVU1933
	.loc 2 303 42 view .LVU1934
	jmp	.L78	 #
.LVL550:
.L528:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:300:     if(!tick(c)) { MARK_SPAN(c,331,334); goto cleanup; }
	.loc 2 300 20 is_stmt 0 discriminator 1 view .LVU1935
	movdqa	xmm0, XMMWORD PTR .LC60[rip]	 # tmp759,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL551:
	.loc 2 300 20 is_stmt 1 discriminator 1 view .LVU1936
	.loc 2 300 20 discriminator 1 view .LVU1937
	.loc 2 300 20 discriminator 1 view .LVU1938
	.loc 2 300 20 view .LVU1939
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:300:     if(!tick(c)) { MARK_SPAN(c,331,334); goto cleanup; }
	.loc 2 300 20 is_stmt 0 discriminator 1 view .LVU1940
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp759
	.loc 2 300 20 is_stmt 1 view .LVU1941
	.loc 2 300 42 view .LVU1942
	jmp	.L78	 #
.LVL552:
.L454:
	.loc 2 300 42 is_stmt 0 view .LVU1943
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL553:
	.loc 2 300 42 view .LVU1944
	jmp	.L78	 #
.LVL554:
.L452:
	.loc 2 300 42 view .LVU1945
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL555:
	.loc 2 300 42 view .LVU1946
	jmp	.L78	 #
.LVL556:
.L451:
	.loc 2 300 42 view .LVU1947
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL557:
	.loc 2 300 42 view .LVU1948
	jmp	.L78	 #
.LVL558:
.L450:
	.loc 2 300 42 view .LVU1949
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL559:
	.loc 2 300 42 view .LVU1950
	jmp	.L78	 #
.LVL560:
.L527:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:271:     if(!tick(c)) { MARK_SPAN(c,312,313); goto cleanup; }
	.loc 2 271 20 discriminator 1 view .LVU1951
	movdqa	xmm0, XMMWORD PTR .LC54[rip]	 # tmp742,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL561:
	.loc 2 271 20 is_stmt 1 discriminator 1 view .LVU1952
	.loc 2 271 20 discriminator 1 view .LVU1953
	.loc 2 271 20 discriminator 1 view .LVU1954
	.loc 2 271 20 view .LVU1955
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:271:     if(!tick(c)) { MARK_SPAN(c,312,313); goto cleanup; }
	.loc 2 271 20 is_stmt 0 discriminator 1 view .LVU1956
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp742
	.loc 2 271 20 is_stmt 1 view .LVU1957
	.loc 2 271 42 view .LVU1958
	jmp	.L78	 #
.LVL562:
.L449:
	.loc 2 271 42 is_stmt 0 view .LVU1959
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL563:
	.loc 2 271 42 view .LVU1960
	jmp	.L78	 #
.LVL564:
.L448:
	.loc 2 271 42 view .LVU1961
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL565:
	.loc 2 271 42 view .LVU1962
	jmp	.L78	 #
.LVL566:
.L526:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:264:     if(!tick(c)) { MARK_SPAN(c,307,308); goto cleanup; }
	.loc 2 264 20 discriminator 1 view .LVU1963
	movdqa	xmm0, XMMWORD PTR .LC53[rip]	 # tmp735,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL567:
	.loc 2 264 20 is_stmt 1 discriminator 1 view .LVU1964
	.loc 2 264 20 discriminator 1 view .LVU1965
	.loc 2 264 20 discriminator 1 view .LVU1966
	.loc 2 264 20 view .LVU1967
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:264:     if(!tick(c)) { MARK_SPAN(c,307,308); goto cleanup; }
	.loc 2 264 20 is_stmt 0 discriminator 1 view .LVU1968
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp735
	.loc 2 264 20 is_stmt 1 view .LVU1969
	.loc 2 264 42 view .LVU1970
	jmp	.L78	 #
.LVL568:
.L447:
	.loc 2 264 42 is_stmt 0 view .LVU1971
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL569:
	.loc 2 264 42 view .LVU1972
	jmp	.L78	 #
.LVL570:
.L149:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:261:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 261 20 discriminator 1 view .LVU1973
	movdqa	xmm0, XMMWORD PTR .LC52[rip]	 # tmp733,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL571:
	.loc 2 261 20 is_stmt 1 discriminator 1 view .LVU1974
	.loc 2 261 20 discriminator 1 view .LVU1975
	.loc 2 261 20 discriminator 1 view .LVU1976
	.loc 2 261 20 view .LVU1977
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:261:     if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
	.loc 2 261 20 is_stmt 0 discriminator 1 view .LVU1978
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp733
	.loc 2 261 20 is_stmt 1 view .LVU1979
	.loc 2 261 42 view .LVU1980
	jmp	.L78	 #
.LVL572:
.L446:
	.loc 2 261 42 is_stmt 0 view .LVU1981
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL573:
	.loc 2 261 42 view .LVU1982
	jmp	.L78	 #
.LVL574:
.L525:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:258:     if(!tick(c)) { MARK_SPAN(c,266,269); goto cleanup; }
	.loc 2 258 20 discriminator 1 view .LVU1983
	movdqa	xmm0, XMMWORD PTR .LC51[rip]	 # tmp731,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL575:
	.loc 2 258 20 is_stmt 1 discriminator 1 view .LVU1984
	.loc 2 258 20 discriminator 1 view .LVU1985
	.loc 2 258 20 discriminator 1 view .LVU1986
	.loc 2 258 20 view .LVU1987
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:258:     if(!tick(c)) { MARK_SPAN(c,266,269); goto cleanup; }
	.loc 2 258 20 is_stmt 0 discriminator 1 view .LVU1988
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp731
	.loc 2 258 20 is_stmt 1 view .LVU1989
	.loc 2 258 42 view .LVU1990
	jmp	.L78	 #
.LVL576:
.L445:
	.loc 2 258 42 is_stmt 0 view .LVU1991
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
.LVL577:
	.loc 2 258 42 view .LVU1992
	jmp	.L78	 #
.LVL578:
.L443:
	.loc 2 258 42 view .LVU1993
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	jmp	.L78	 #
.LVL579:
.L524:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:250:     if(!tick(c)) { MARK_SPAN(c,285,286); goto cleanup; }
	.loc 2 250 20 discriminator 1 view .LVU1994
	movdqa	xmm0, XMMWORD PTR .LC50[rip]	 # tmp723,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	.loc 2 250 20 is_stmt 1 discriminator 1 view .LVU1995
	.loc 2 250 20 discriminator 1 view .LVU1996
	.loc 2 250 20 discriminator 1 view .LVU1997
	.loc 2 250 20 view .LVU1998
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:250:     if(!tick(c)) { MARK_SPAN(c,285,286); goto cleanup; }
	.loc 2 250 20 is_stmt 0 discriminator 1 view .LVU1999
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp723
	.loc 2 250 20 is_stmt 1 view .LVU2000
	.loc 2 250 42 view .LVU2001
	jmp	.L78	 #
.L140:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:280:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 280 9 is_stmt 0 view .LVU2002
	mov	QWORD PTR 136[rsp], rbx	 # %sfp, s5
.LVL580:
	.loc 2 280 9 view .LVU2003
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	.loc 2 245 27 is_stmt 1 discriminator 2 view .LVU2004
.LDL6:
	.loc 2 279 5 view .LVU2005
	.loc 2 280 5 view .LVU2006
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:280:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 280 9 is_stmt 0 view .LVU2007
	call	tick	 #
.LVL581:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:280:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 280 7 discriminator 1 view .LVU2008
	test	al, al	 # tmp1063
	je	.L535	 #,
	.loc 2 281 5 is_stmt 1 view .LVU2009
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:281:     if(c->fault) goto cleanup;
	.loc 2 281 7 is_stmt 0 view .LVU2010
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 282 5 is_stmt 1 view .LVU2011
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:282:     if(!tick(c)) { MARK_SPAN(c,405,406); goto cleanup; }
	.loc 2 282 9 is_stmt 0 view .LVU2012
	call	tick	 #
.LVL582:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:282:     if(!tick(c)) { MARK_SPAN(c,405,406); goto cleanup; }
	.loc 2 282 7 discriminator 1 view .LVU2013
	test	al, al	 # tmp1076
	je	.L536	 #,
	.loc 2 283 5 is_stmt 1 view .LVU2014
	.loc 2 284 5 view .LVU2015
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:284:     if(c->fault) goto cleanup;
	.loc 2 284 7 is_stmt 0 view .LVU2016
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 285 5 is_stmt 1 view .LVU2017
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:285:     if(!tick(c)) { MARK_SPAN(c,393,396); goto cleanup; }
	.loc 2 285 9 is_stmt 0 view .LVU2018
	call	tick	 #
.LVL583:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:285:     if(!tick(c)) { MARK_SPAN(c,393,396); goto cleanup; }
	.loc 2 285 7 discriminator 1 view .LVU2019
	test	al, al	 # tmp1077
	je	.L537	 #,
	.loc 2 286 5 is_stmt 1 view .LVU2020
	.loc 2 287 5 view .LVU2021
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:287:     if(c->fault) goto cleanup;
	.loc 2 287 7 is_stmt 0 view .LVU2022
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 288 5 is_stmt 1 view .LVU2023
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:288:     if(!tick(c)) { MARK_SPAN(c,420,421); goto cleanup; }
	.loc 2 288 9 is_stmt 0 view .LVU2024
	call	tick	 #
.LVL584:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:288:     if(!tick(c)) { MARK_SPAN(c,420,421); goto cleanup; }
	.loc 2 288 7 discriminator 1 view .LVU2025
	test	al, al	 # tmp1078
	je	.L538	 #,
	.loc 2 289 5 is_stmt 1 view .LVU2026
	.loc 2 290 5 view .LVU2027
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:290:     if(c->fault) goto cleanup;
	.loc 2 290 7 is_stmt 0 view .LVU2028
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 291 5 is_stmt 1 view .LVU2029
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:291:     if(!tick(c)) { MARK_SPAN(c,423,428); goto cleanup; }
	.loc 2 291 9 is_stmt 0 view .LVU2030
	call	tick	 #
.LVL585:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:291:     if(!tick(c)) { MARK_SPAN(c,423,428); goto cleanup; }
	.loc 2 291 7 discriminator 1 view .LVU2031
	test	al, al	 # tmp1079
	je	.L539	 #,
	.loc 2 292 5 is_stmt 1 view .LVU2032
.LVL586:
	.loc 2 293 5 view .LVU2033
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:293:     if(c->fault) goto cleanup;
	.loc 2 293 7 is_stmt 0 view .LVU2034
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 294 5 is_stmt 1 view .LVU2035
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:294:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 294 9 is_stmt 0 view .LVU2036
	call	tick	 #
.LVL587:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:294:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 294 7 discriminator 1 view .LVU2037
	test	al, al	 # tmp1080
	je	.L540	 #,
	.loc 2 295 5 is_stmt 1 view .LVU2038
	.loc 2 296 5 view .LVU2039
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:296:     if(c->fault) goto cleanup;
	.loc 2 296 7 is_stmt 0 view .LVU2040
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 297 5 is_stmt 1 view .LVU2041
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:297:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 297 9 is_stmt 0 view .LVU2042
	call	tick	 #
.LVL588:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:297:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 297 7 discriminator 1 view .LVU2043
	test	al, al	 # tmp1081
	je	.L139	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:295:     s9=r52;
	.loc 2 295 7 view .LVU2044
	xor	eax, eax	 #
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:390:     MARK_SPAN(c,411,414);
	.loc 2 390 5 view .LVU2045
	mov	QWORD PTR 96[rsp], rbx	 # %sfp, _1141
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:286:     s8=r51;
	.loc 2 286 7 view .LVU2046
	xor	edx, edx	 # s8
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:372:     MARK_SPAN(c,454,462);
	.loc 2 372 5 view .LVU2047
	movdqa	xmm11, XMMWORD PTR .LC69[rip]	 # tmp984,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:295:     s9=r52;
	.loc 2 295 7 view .LVU2048
	mov	QWORD PTR 104[rsp], rax	 # %sfp,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:390:     MARK_SPAN(c,411,414);
	.loc 2 390 5 view .LVU2049
	mov	rbx, QWORD PTR 168[rsp]	 # D.101727, %sfp
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:377:     MARK_SPAN(c,446,451);
	.loc 2 377 5 view .LVU2050
	movdqa	xmm10, XMMWORD PTR .LC68[rip]	 # tmp985,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:390:     MARK_SPAN(c,411,414);
	.loc 2 390 5 view .LVU2051
	mov	QWORD PTR 88[rsp], r15	 # %sfp, tmp942
	mov	r15, rdx	 # s8, s8
	movdqa	xmm9, XMMWORD PTR .LC59[rip]	 # tmp986,
.LVL589:
.L160:
	.loc 2 352 6 is_stmt 1 view .LVU2052
	.loc 2 353 5 view .LVU2053
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:353:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 353 9 is_stmt 0 view .LVU2054
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL590:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:353:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 353 7 discriminator 1 view .LVU2055
	test	al, al	 # tmp1097
	je	.L486	 #,
	.loc 2 354 5 is_stmt 1 view .LVU2056
.LVL591:
	.loc 2 355 5 view .LVU2057
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:355:     if(c->fault) goto cleanup;
	.loc 2 355 7 is_stmt 0 view .LVU2058
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L471	 #,
	.loc 2 356 5 is_stmt 1 view .LVU2059
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:356:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 356 9 is_stmt 0 view .LVU2060
	call	tick	 #
.LVL592:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:356:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 356 7 discriminator 1 view .LVU2061
	test	al, al	 # tmp1098
	je	.L486	 #,
	.loc 2 357 5 is_stmt 1 view .LVU2062
.LVL593:
	.loc 2 358 5 view .LVU2063
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:358:     if(c->fault) goto cleanup;
	.loc 2 358 7 is_stmt 0 view .LVU2064
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L473	 #,
	.loc 2 359 5 is_stmt 1 view .LVU2065
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:359:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 359 9 is_stmt 0 view .LVU2066
	call	tick	 #
.LVL594:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:359:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 359 7 discriminator 1 view .LVU2067
	test	al, al	 # tmp1099
	je	.L474	 #,
	.loc 2 360 5 is_stmt 1 view .LVU2068
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:360:     if(r55) goto b11; else goto b12;
	.loc 2 360 7 is_stmt 0 view .LVU2069
	mov	rdx, QWORD PTR 104[rsp]	 # s9, %sfp
	cmp	QWORD PTR 136[rsp], rdx	 # %sfp, s9
	jle	.L180	 #,
	.loc 2 360 13 is_stmt 1 discriminator 1 view .LVU2070
.LDL7:
	.loc 2 361 6 view .LVU2071
	.loc 2 362 5 view .LVU2072
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:362:     if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
	.loc 2 362 9 is_stmt 0 view .LVU2073
	call	tick	 #
.LVL595:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:362:     if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
	.loc 2 362 7 discriminator 1 view .LVU2074
	test	al, al	 # tmp1100
	je	.L479	 #,
	.loc 2 363 5 is_stmt 1 view .LVU2075
.LVL596:
	.loc 2 364 5 view .LVU2076
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:364:     if(c->fault) goto cleanup;
	.loc 2 364 7 is_stmt 0 view .LVU2077
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L475	 #,
	.loc 2 365 5 is_stmt 1 view .LVU2078
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:365:     if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
	.loc 2 365 9 is_stmt 0 view .LVU2079
	call	tick	 #
.LVL597:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:365:     if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
	.loc 2 365 7 discriminator 1 view .LVU2080
	test	al, al	 # tmp1102
	je	.L186	 #,
	.loc 2 366 5 is_stmt 1 view .LVU2081
.LVL598:
.LBB630:
.LBI630:
	.loc 1 91 12 view .LVU2082
.LBB631:
	.loc 1 91 35 view .LVU2083
	.loc 1 91 57 view .LVU2084
	.loc 1 91 74 view .LVU2085
	.loc 1 91 74 is_stmt 0 view .LVU2086
.LBE631:
.LBE630:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:366:     put_ref(c,&r57,borrow_ref(s4));
	.loc 2 366 5 discriminator 1 view .LVU2087
	mov	rax, QWORD PTR 400[rsp]	 # D.101727, s4.buffer
	mov	r8, QWORD PTR 128[rsp]	 #, %sfp
.LBB633:
.LBB632:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:91: static Ref borrow_ref(Ref from) { PROFILE(ref_borrows); from.owns=false; return from; }
	.loc 1 91 81 view .LVU2088
	xor	bl, bl	 # D.101727
.LVL599:
	.loc 1 91 81 view .LVU2089
.LBE632:
.LBE633:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:366:     put_ref(c,&r57,borrow_ref(s4));
	.loc 2 366 5 discriminator 1 view .LVU2090
	lea	rdx, 352[rsp]	 # tmp804,
	mov	QWORD PTR 184[rsp], rbx	 #, D.101727
	mov	QWORD PTR 176[rsp], rax	 #, D.101727
	call	put_ref	 #
.LVL600:
	.loc 2 367 5 is_stmt 1 view .LVU2091
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:367:     if(c->fault) goto cleanup;
	.loc 2 367 7 is_stmt 0 view .LVU2092
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L476	 #,
	.loc 2 368 5 is_stmt 1 view .LVU2093
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:368:     if(!tick(c)) { MARK_SPAN(c,463,464); goto cleanup; }
	.loc 2 368 9 is_stmt 0 view .LVU2094
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL601:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:368:     if(!tick(c)) { MARK_SPAN(c,463,464); goto cleanup; }
	.loc 2 368 7 discriminator 1 view .LVU2095
	test	al, al	 # tmp1103
	je	.L541	 #,
	.loc 2 369 5 is_stmt 1 view .LVU2096
.LVL602:
	.loc 2 370 5 view .LVU2097
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:370:     if(c->fault) goto cleanup;
	.loc 2 370 7 is_stmt 0 view .LVU2098
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L477	 #,
	.loc 2 371 5 is_stmt 1 view .LVU2099
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:371:     if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
	.loc 2 371 9 is_stmt 0 view .LVU2100
	call	tick	 #
.LVL603:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:371:     if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
	.loc 2 371 7 discriminator 1 view .LVU2101
	test	al, al	 # tmp1104
	je	.L186	 #,
	.loc 2 372 5 is_stmt 1 view .LVU2102
	.loc 2 372 5 view .LVU2103
	.loc 2 372 5 view .LVU2104
	.loc 2 372 5 view .LVU2105
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:373:     r59 = get_i64(c,r57,r58);
	.loc 2 373 11 is_stmt 0 view .LVU2106
	mov	r8, QWORD PTR 104[rsp]	 #, %sfp
	mov	rdx, QWORD PTR 352[rsp]	 #, MEM[(struct Buffer * *)&r57]
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:372:     MARK_SPAN(c,454,462);
	.loc 2 372 5 view .LVU2107
	movups	XMMWORD PTR 456[rsp], xmm11	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp984
	.loc 2 372 5 is_stmt 1 view .LVU2108
	.loc 2 373 5 view .LVU2109
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:373:     r59 = get_i64(c,r57,r58);
	.loc 2 373 11 is_stmt 0 view .LVU2110
	call	get_i64.isra.0	 #
.LVL604:
	.loc 2 374 5 is_stmt 1 view .LVU2111
	lea	rdx, 352[rsp]	 # tmp812,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:373:     r59 = get_i64(c,r57,r58);
	.loc 2 373 11 is_stmt 0 view .LVU2112
	mov	QWORD PTR 112[rsp], rax	 # %sfp, tmp1105
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:374:     drop_ref(c,&r57);
	.loc 2 374 5 view .LVU2113
	call	drop_ref	 #
.LVL605:
	.loc 2 375 5 is_stmt 1 view .LVU2114
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:375:     if(c->fault) goto cleanup;
	.loc 2 375 7 is_stmt 0 view .LVU2115
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L478	 #,
	.loc 2 376 5 is_stmt 1 view .LVU2116
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:376:     if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
	.loc 2 376 9 is_stmt 0 view .LVU2117
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL606:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:376:     if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
	.loc 2 376 7 discriminator 1 view .LVU2118
	test	al, al	 # tmp1106
	je	.L479	 #,
	.loc 2 377 5 is_stmt 1 view .LVU2119
	.loc 2 377 5 view .LVU2120
	.loc 2 377 5 view .LVU2121
	.loc 2 377 5 view .LVU2122
	movups	XMMWORD PTR 456[rsp], xmm10	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp985
	.loc 2 377 5 view .LVU2123
	.loc 2 378 5 view .LVU2124
.LVL607:
.LBB634:
.LBI634:
	.loc 1 109 16 view .LVU2125
.LBB635:
	.loc 1 110 5 view .LVU2126
	.loc 1 110 18 view .LVU2127
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 is_stmt 0 view .LVU2128
	mov	rax, QWORD PTR 112[rsp]	 # r59, %sfp
	add	rax, r15	 # r59, s8
.LVL608:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 discriminator 1 view .LVU2129
	mov	r15, rax	 # s8, tmp816
.LVL609:
.LBB636:
.LBB637:
.LBB638:
.LBB639:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 56 view .LVU2130
	mov	rax, QWORD PTR 448[rsp]	 # pretmp_393, c.fault
.LVL610:
	.loc 1 53 56 view .LVU2131
.LBE639:
.LBE638:
.LBE637:
.LBE636:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 21 discriminator 1 view .LVU2132
	jno	.L189	 #,
.LBB646:
.LBB644:
.LBB642:
.LBB640:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 view .LVU2133
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL611:
	.loc 1 53 53 view .LVU2134
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
.LVL612:
	.loc 1 53 53 view .LVU2135
.LBE640:
.LBE642:
.LBE644:
.LBI636:
	.loc 1 109 16 is_stmt 1 view .LVU2136
.LBB645:
	.loc 1 110 56 discriminator 1 view .LVU2137
.LBB643:
.LBI638:
	.loc 1 53 13 view .LVU2138
.LBB641:
	.loc 1 53 50 view .LVU2139
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:53: static void fail(Context *c, const char *code) { if (!c->fault) c->fault=code; }
	.loc 1 53 53 is_stmt 0 view .LVU2140
	test	rax, rax	 # pretmp_393
	jne	.L78	 #,
	jmp	.L115	 #
.LVL613:
.L442:
	.loc 1 53 53 view .LVU2141
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	jmp	.L78	 #
.L440:
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	jmp	.L78	 #
.L438:
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	jmp	.L78	 #
.L444:
.LBE641:
.LBE643:
.LBE645:
.LBE646:
.LBE635:
.LBE634:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:247:     if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
	.loc 2 247 20 discriminator 1 view .LVU2142
	movdqa	xmm0, XMMWORD PTR .LC49[rip]	 # tmp718,
	mov	rbp, QWORD PTR 88[rsp]	 # _1147, %sfp
	mov	rsi, QWORD PTR 96[rsp]	 # _1144, %sfp
	mov	rbx, QWORD PTR 104[rsp]	 # _1141, %sfp
	mov	r12, QWORD PTR 112[rsp]	 # _1140, %sfp
	.loc 2 247 20 is_stmt 1 discriminator 1 view .LVU2143
	.loc 2 247 20 discriminator 1 view .LVU2144
	.loc 2 247 20 discriminator 1 view .LVU2145
	.loc 2 247 20 view .LVU2146
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:247:     if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
	.loc 2 247 20 is_stmt 0 discriminator 1 view .LVU2147
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp718
	.loc 2 247 20 is_stmt 1 view .LVU2148
	.loc 2 247 42 view .LVU2149
	jmp	.L78	 #
.LVL614:
.L189:
.LBB648:
.LBB647:
	.loc 1 110 78 discriminator 3 view .LVU2150
	.loc 1 110 78 is_stmt 0 discriminator 3 view .LVU2151
.LBE647:
.LBE648:
	.loc 2 379 5 is_stmt 1 view .LVU2152
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:379:     if(c->fault) goto cleanup;
	.loc 2 379 7 is_stmt 0 view .LVU2153
	test	rax, rax	 # pretmp_393
	jne	.L480	 #,
	.loc 2 380 5 is_stmt 1 view .LVU2154
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:380:     if(!tick(c)) { MARK_SPAN(c,438,443); goto cleanup; }
	.loc 2 380 9 is_stmt 0 view .LVU2155
	call	tick	 #
.LVL615:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:380:     if(!tick(c)) { MARK_SPAN(c,438,443); goto cleanup; }
	.loc 2 380 7 discriminator 1 view .LVU2156
	test	al, al	 # tmp1107
	je	.L542	 #,
	.loc 2 381 5 is_stmt 1 view .LVU2157
	.loc 2 382 5 view .LVU2158
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:382:     if(c->fault) goto cleanup;
	.loc 2 382 7 is_stmt 0 view .LVU2159
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L481	 #,
	.loc 2 383 5 is_stmt 1 view .LVU2160
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:383:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 383 9 is_stmt 0 view .LVU2161
	call	tick	 #
.LVL616:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:383:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 383 7 discriminator 1 view .LVU2162
	test	al, al	 # tmp1108
	je	.L486	 #,
	.loc 2 384 5 is_stmt 1 view .LVU2163
.LVL617:
	.loc 2 385 5 view .LVU2164
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:385:     if(c->fault) goto cleanup;
	.loc 2 385 7 is_stmt 0 view .LVU2165
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L483	 #,
	.loc 2 386 5 is_stmt 1 view .LVU2166
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:386:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 386 9 is_stmt 0 view .LVU2167
	call	tick	 #
.LVL618:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:386:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 386 7 discriminator 1 view .LVU2168
	test	al, al	 # tmp1109
	je	.L486	 #,
	.loc 2 387 5 is_stmt 1 view .LVU2169
.LVL619:
	.loc 2 388 5 view .LVU2170
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:388:     if(c->fault) goto cleanup;
	.loc 2 388 7 is_stmt 0 view .LVU2171
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L485	 #,
	.loc 2 389 5 is_stmt 1 view .LVU2172
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:389:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 389 9 is_stmt 0 view .LVU2173
	call	tick	 #
.LVL620:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:389:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 389 7 discriminator 1 view .LVU2174
	test	al, al	 # tmp1110
	je	.L486	 #,
	.loc 2 390 5 is_stmt 1 view .LVU2175
	.loc 2 390 5 view .LVU2176
	.loc 2 390 5 view .LVU2177
	.loc 2 390 5 view .LVU2178
.LBB649:
.LBB650:
 # D:\ccl\docs\evidence\s3\assembly-01\inputs\experiments\native-core\v2/runtime.h:110:     int64_t out; if (__builtin_add_overflow(a,b,&out)) fail(c,"E_OVERFLOW"); return out;
	.loc 1 110 22 is_stmt 0 view .LVU2179
	add	QWORD PTR 104[rsp], 1	 # %sfp,
.LVL621:
	.loc 1 110 22 view .LVU2180
.LBE650:
.LBE649:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:392:     if(c->fault) goto cleanup;
	.loc 2 392 7 view .LVU2181
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:390:     MARK_SPAN(c,411,414);
	.loc 2 390 5 view .LVU2182
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp986
	.loc 2 390 5 is_stmt 1 view .LVU2183
	.loc 2 391 5 view .LVU2184
.LVL622:
.LBB652:
.LBI649:
	.loc 1 109 16 view .LVU2185
.LBB651:
	.loc 1 110 5 view .LVU2186
	.loc 1 110 18 view .LVU2187
	.loc 1 110 78 discriminator 3 view .LVU2188
	.loc 1 110 78 is_stmt 0 discriminator 3 view .LVU2189
.LBE651:
.LBE652:
	.loc 2 392 5 is_stmt 1 view .LVU2190
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:392:     if(c->fault) goto cleanup;
	.loc 2 392 7 is_stmt 0 view .LVU2191
	jne	.L487	 #,
	.loc 2 393 5 is_stmt 1 view .LVU2192
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:393:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 393 9 is_stmt 0 view .LVU2193
	call	tick	 #
.LVL623:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:393:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 393 7 discriminator 1 view .LVU2194
	test	al, al	 # tmp1111
	je	.L488	 #,
	.loc 2 394 5 is_stmt 1 view .LVU2195
.LVL624:
	.loc 2 395 5 view .LVU2196
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:395:     if(c->fault) goto cleanup;
	.loc 2 395 7 is_stmt 0 view .LVU2197
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L489	 #,
	.loc 2 396 5 is_stmt 1 view .LVU2198
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:396:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 396 9 is_stmt 0 view .LVU2199
	call	tick	 #
.LVL625:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:396:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 396 7 discriminator 1 view .LVU2200
	test	al, al	 # tmp1112
	jne	.L160	 #,
.LVL626:
.L474:
	.loc 2 396 7 discriminator 1 view .LVU2201
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L139	 #
.LVL627:
.L489:
	.loc 2 396 7 discriminator 1 view .LVU2202
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL628:
	.loc 2 396 7 discriminator 1 view .LVU2203
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL629:
.L488:
	.loc 2 396 7 discriminator 1 view .LVU2204
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL630:
	.loc 2 396 7 discriminator 1 view .LVU2205
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL631:
.L487:
	.loc 2 396 7 discriminator 1 view .LVU2206
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL632:
	.loc 2 396 7 discriminator 1 view .LVU2207
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL633:
.L485:
	.loc 2 396 7 discriminator 1 view .LVU2208
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL634:
	.loc 2 396 7 discriminator 1 view .LVU2209
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL635:
.L483:
	.loc 2 396 7 discriminator 1 view .LVU2210
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL636:
	.loc 2 396 7 discriminator 1 view .LVU2211
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL637:
.L481:
	.loc 2 396 7 discriminator 1 view .LVU2212
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL638:
	.loc 2 396 7 discriminator 1 view .LVU2213
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL639:
.L542:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:380:     if(!tick(c)) { MARK_SPAN(c,438,443); goto cleanup; }
	.loc 2 380 20 discriminator 1 view .LVU2214
	movdqa	xmm0, XMMWORD PTR .LC71[rip]	 # tmp818,
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL640:
	.loc 2 380 20 discriminator 1 view .LVU2215
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	.loc 2 380 20 is_stmt 1 discriminator 1 view .LVU2216
	.loc 2 380 20 discriminator 1 view .LVU2217
	.loc 2 380 20 discriminator 1 view .LVU2218
	.loc 2 380 20 view .LVU2219
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:380:     if(!tick(c)) { MARK_SPAN(c,438,443); goto cleanup; }
	.loc 2 380 20 is_stmt 0 discriminator 1 view .LVU2220
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp818
	.loc 2 380 20 is_stmt 1 view .LVU2221
	.loc 2 380 42 view .LVU2222
	jmp	.L78	 #
.LVL641:
.L480:
	.loc 2 380 42 is_stmt 0 view .LVU2223
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
.LVL642:
	.loc 2 380 42 view .LVU2224
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL643:
.L473:
	.loc 2 380 42 view .LVU2225
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL644:
.L478:
	.loc 2 380 42 view .LVU2226
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL645:
.L477:
	.loc 2 380 42 view .LVU2227
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL646:
.L541:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:368:     if(!tick(c)) { MARK_SPAN(c,463,464); goto cleanup; }
	.loc 2 368 20 discriminator 1 view .LVU2228
	movdqa	xmm0, XMMWORD PTR .LC70[rip]	 # tmp807,
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	.loc 2 368 20 is_stmt 1 discriminator 1 view .LVU2229
	.loc 2 368 20 discriminator 1 view .LVU2230
	.loc 2 368 20 discriminator 1 view .LVU2231
	.loc 2 368 20 view .LVU2232
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:368:     if(!tick(c)) { MARK_SPAN(c,463,464); goto cleanup; }
	.loc 2 368 20 is_stmt 0 discriminator 1 view .LVU2233
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp807
	.loc 2 368 20 is_stmt 1 view .LVU2234
	.loc 2 368 42 view .LVU2235
	jmp	.L78	 #
.L476:
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL647:
.L479:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:362:     if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
	.loc 2 362 20 is_stmt 0 discriminator 1 view .LVU2236
	movdqa	xmm0, XMMWORD PTR .LC68[rip]	 # tmp800,
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	.loc 2 362 20 is_stmt 1 discriminator 1 view .LVU2237
	.loc 2 362 20 discriminator 1 view .LVU2238
	.loc 2 362 20 discriminator 1 view .LVU2239
	.loc 2 362 20 view .LVU2240
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:362:     if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
	.loc 2 362 20 is_stmt 0 discriminator 1 view .LVU2241
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp800
	.loc 2 362 20 is_stmt 1 view .LVU2242
	.loc 2 362 42 view .LVU2243
	jmp	.L78	 #
.L180:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:399:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 399 9 is_stmt 0 view .LVU2244
	mov	rdx, r15	 # s8, s8
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	.loc 2 360 28 is_stmt 1 discriminator 2 view .LVU2245
.LDL8:
	.loc 2 398 6 view .LVU2246
	.loc 2 399 5 view .LVU2247
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:399:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 399 9 is_stmt 0 view .LVU2248
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	call	tick	 #
.LVL648:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:399:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 399 7 discriminator 1 view .LVU2249
	test	al, al	 # tmp1101
	je	.L179	 #,
	.loc 2 400 5 is_stmt 1 view .LVU2250
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:400:     if(c->fault) goto cleanup;
	.loc 2 400 7 is_stmt 0 view .LVU2251
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 401 5 is_stmt 1 view .LVU2252
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:401:     if(!tick(c)) { MARK_SPAN(c,476,481); goto cleanup; }
	.loc 2 401 9 is_stmt 0 view .LVU2253
	call	tick	 #
.LVL649:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:401:     if(!tick(c)) { MARK_SPAN(c,476,481); goto cleanup; }
	.loc 2 401 7 discriminator 1 view .LVU2254
	test	al, al	 # tmp1113
	je	.L543	 #,
	.loc 2 402 5 is_stmt 1 view .LVU2255
.LVL650:
	.loc 2 403 5 view .LVU2256
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:403:     if(c->fault) goto cleanup;
	.loc 2 403 7 is_stmt 0 view .LVU2257
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 404 5 is_stmt 1 view .LVU2258
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:404:     if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
	.loc 2 404 9 is_stmt 0 view .LVU2259
	call	tick	 #
.LVL651:
	movdqa	xmm9, XMMWORD PTR .LC73[rip]	 # tmp946,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:404:     if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
	.loc 2 404 7 discriminator 1 view .LVU2260
	test	al, al	 # tmp1114
	jne	.L192	 #,
.L193:
	.loc 2 404 20 is_stmt 1 discriminator 1 view .LVU2261
	.loc 2 404 20 discriminator 1 view .LVU2262
	.loc 2 404 20 discriminator 1 view .LVU2263
	.loc 2 404 20 view .LVU2264
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:404:     if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
	.loc 2 404 20 is_stmt 0 discriminator 1 view .LVU2265
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp946
	.loc 2 404 20 is_stmt 1 view .LVU2266
	.loc 2 404 42 view .LVU2267
	jmp	.L78	 #
.LVL652:
.L186:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:365:     if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
	.loc 2 365 20 is_stmt 0 discriminator 1 view .LVU2268
	movdqa	xmm0, XMMWORD PTR .LC69[rip]	 # tmp802,
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	.loc 2 365 20 is_stmt 1 discriminator 1 view .LVU2269
	.loc 2 365 20 discriminator 1 view .LVU2270
	.loc 2 365 20 discriminator 1 view .LVU2271
	.loc 2 365 20 view .LVU2272
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:365:     if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
	.loc 2 365 20 is_stmt 0 discriminator 1 view .LVU2273
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp802
	.loc 2 365 20 is_stmt 1 view .LVU2274
	.loc 2 365 42 view .LVU2275
	jmp	.L78	 #
.L475:
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL653:
.L192:
	.loc 2 405 5 view .LVU2276
	.loc 2 405 5 view .LVU2277
	.loc 2 405 5 view .LVU2278
	.loc 2 405 5 view .LVU2279
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp946
	.loc 2 405 5 view .LVU2280
	.loc 2 406 5 view .LVU2281
	call	print_i64	 #
.LVL654:
	.loc 2 407 5 view .LVU2282
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:407:     if(c->fault) goto cleanup;
	.loc 2 407 7 is_stmt 0 view .LVU2283
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 408 5 is_stmt 1 view .LVU2284
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:408:     if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
	.loc 2 408 9 is_stmt 0 view .LVU2285
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL655:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:408:     if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
	.loc 2 408 7 discriminator 1 view .LVU2286
	test	al, al	 # tmp1115
	je	.L193	 #,
	.loc 2 409 5 is_stmt 1 view .LVU2287
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:409:     if(c->fault) goto cleanup;
	.loc 2 409 7 is_stmt 0 view .LVU2288
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 410 5 is_stmt 1 view .LVU2289
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:410:     if(!tick(c)) { MARK_SPAN(c,493,498); goto cleanup; }
	.loc 2 410 9 is_stmt 0 view .LVU2290
	call	tick	 #
.LVL656:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:410:     if(!tick(c)) { MARK_SPAN(c,493,498); goto cleanup; }
	.loc 2 410 7 discriminator 1 view .LVU2291
	test	al, al	 # tmp1116
	je	.L544	 #,
	.loc 2 411 5 is_stmt 1 view .LVU2292
.LVL657:
	.loc 2 412 5 view .LVU2293
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:412:     if(c->fault) goto cleanup;
	.loc 2 412 7 is_stmt 0 view .LVU2294
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 413 5 is_stmt 1 view .LVU2295
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:413:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 413 9 is_stmt 0 view .LVU2296
	call	tick	 #
.LVL658:
	movdqa	xmm9, XMMWORD PTR .LC75[rip]	 # tmp947,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:413:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 413 7 discriminator 1 view .LVU2297
	test	al, al	 # tmp1117
	jne	.L195	 #,
.L196:
	.loc 2 413 20 is_stmt 1 discriminator 1 view .LVU2298
	.loc 2 413 20 discriminator 1 view .LVU2299
	.loc 2 413 20 discriminator 1 view .LVU2300
	.loc 2 413 20 view .LVU2301
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:413:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 413 20 is_stmt 0 discriminator 1 view .LVU2302
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp947
	.loc 2 413 20 is_stmt 1 view .LVU2303
	.loc 2 413 42 view .LVU2304
	jmp	.L78	 #
.LVL659:
.L543:
	.loc 2 401 20 discriminator 1 view .LVU2305
	.loc 2 401 20 discriminator 1 view .LVU2306
	.loc 2 401 20 discriminator 1 view .LVU2307
	.loc 2 401 20 view .LVU2308
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:401:     if(!tick(c)) { MARK_SPAN(c,476,481); goto cleanup; }
	.loc 2 401 20 is_stmt 0 discriminator 1 view .LVU2309
	movdqa	xmm0, XMMWORD PTR .LC72[rip]	 # tmp826,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp826
	.loc 2 401 20 is_stmt 1 view .LVU2310
	.loc 2 401 42 view .LVU2311
	jmp	.L78	 #
.LVL660:
.L486:
	.loc 2 401 42 is_stmt 0 view .LVU2312
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
.L179:
	.loc 2 353 20 is_stmt 1 discriminator 1 view .LVU2313
	.loc 2 353 20 discriminator 1 view .LVU2314
	.loc 2 353 20 discriminator 1 view .LVU2315
	.loc 2 353 20 view .LVU2316
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:353:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 353 20 is_stmt 0 discriminator 1 view .LVU2317
	movdqa	xmm0, XMMWORD PTR .LC59[rip]	 # tmp795,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp795
	.loc 2 353 20 is_stmt 1 view .LVU2318
	.loc 2 353 42 view .LVU2319
	jmp	.L78	 #
.LVL661:
.L195:
	.loc 2 414 5 view .LVU2320
	.loc 2 414 5 view .LVU2321
	.loc 2 414 5 view .LVU2322
	.loc 2 414 5 view .LVU2323
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:415:     print_i64(c,r66);
	.loc 2 415 5 is_stmt 0 view .LVU2324
	mov	rdx, QWORD PTR 136[rsp]	 #, %sfp
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:414:     MARK_SPAN(c,487,492);
	.loc 2 414 5 view .LVU2325
	movups	XMMWORD PTR 456[rsp], xmm9	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp947
	.loc 2 414 5 is_stmt 1 view .LVU2326
	.loc 2 415 5 view .LVU2327
	call	print_i64	 #
.LVL662:
	.loc 2 416 5 view .LVU2328
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:416:     if(c->fault) goto cleanup;
	.loc 2 416 7 is_stmt 0 view .LVU2329
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 417 5 is_stmt 1 view .LVU2330
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:417:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 417 9 is_stmt 0 view .LVU2331
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL663:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:417:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 417 7 discriminator 1 view .LVU2332
	test	al, al	 # tmp1118
	je	.L196	 #,
	.loc 2 418 5 is_stmt 1 view .LVU2333
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:418:     if(c->fault) goto cleanup;
	.loc 2 418 7 is_stmt 0 view .LVU2334
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 419 5 is_stmt 1 view .LVU2335
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:419:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 419 9 is_stmt 0 view .LVU2336
	call	tick	 #
.LVL664:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:419:     if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
	.loc 2 419 7 discriminator 1 view .LVU2337
	test	al, al	 # tmp1119
	je	.L196	 #,
	.loc 2 420 5 is_stmt 1 view .LVU2338
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:420:     clear_refs(c,(Ref*[]){&s4,&s1,&s0},3);
	.loc 2 420 26 is_stmt 0 view .LVU2339
	mov	rax, QWORD PTR 120[rsp]	 # _1131, %sfp
	movdqa	xmm0, xmm8	 # _1063, tmp943
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:420:     clear_refs(c,(Ref*[]){&s4,&s1,&s0},3);
	.loc 2 420 5 view .LVU2340
	lea	rdx, 416[rsp]	 # tmp842,
	mov	r8d, 3	 #,
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:420:     clear_refs(c,(Ref*[]){&s4,&s1,&s0},3);
	.loc 2 420 26 view .LVU2341
	punpcklqdq	xmm0, xmm6	 # _1063, tmp941
	mov	QWORD PTR 432[rsp], rax	 # D.101726[2], _1131
	movaps	XMMWORD PTR 416[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(struct Ref * *)&D.101726], _1063
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:420:     clear_refs(c,(Ref*[]){&s4,&s1,&s0},3);
	.loc 2 420 5 view .LVU2342
	call	clear_refs	 #
.LVL665:
	.loc 2 421 5 is_stmt 1 view .LVU2343
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:421:     if(c->fault) goto cleanup;
	.loc 2 421 7 is_stmt 0 view .LVU2344
	cmp	QWORD PTR 448[rsp], 0	 # c.fault,
	jne	.L78	 #,
	.loc 2 422 5 is_stmt 1 view .LVU2345
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:422:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 422 9 is_stmt 0 view .LVU2346
	mov	rcx, rdi	 #, tmp944
	call	tick	 #
.LVL666:
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:422:     if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
	.loc 2 422 7 discriminator 1 view .LVU2347
	test	al, al	 # tmp1120
	je	.L139	 #,
	jmp	.L78	 #
.LVL667:
.L544:
	.loc 2 410 20 is_stmt 1 discriminator 1 view .LVU2348
	.loc 2 410 20 discriminator 1 view .LVU2349
	.loc 2 410 20 discriminator 1 view .LVU2350
	.loc 2 410 20 view .LVU2351
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:410:     if(!tick(c)) { MARK_SPAN(c,493,498); goto cleanup; }
	.loc 2 410 20 is_stmt 0 discriminator 1 view .LVU2352
	movdqa	xmm0, XMMWORD PTR .LC74[rip]	 # tmp833,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp833
	.loc 2 410 20 is_stmt 1 view .LVU2353
	.loc 2 410 42 view .LVU2354
	jmp	.L78	 #
.LVL668:
.L471:
	.loc 2 410 42 is_stmt 0 view .LVU2355
	mov	r15, QWORD PTR 88[rsp]	 # tmp942, %sfp
	mov	rbx, QWORD PTR 96[rsp]	 # _1141, %sfp
	jmp	.L78	 #
.LVL669:
.L540:
	.loc 2 294 20 is_stmt 1 discriminator 1 view .LVU2356
	.loc 2 294 20 discriminator 1 view .LVU2357
	.loc 2 294 20 discriminator 1 view .LVU2358
	.loc 2 294 20 view .LVU2359
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:294:     if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
	.loc 2 294 20 is_stmt 0 discriminator 1 view .LVU2360
	movdqa	xmm0, XMMWORD PTR .LC59[rip]	 # tmp757,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp757
	.loc 2 294 20 is_stmt 1 view .LVU2361
	.loc 2 294 42 view .LVU2362
	jmp	.L78	 #
.LVL670:
.L539:
	.loc 2 291 20 discriminator 1 view .LVU2363
	.loc 2 291 20 discriminator 1 view .LVU2364
	.loc 2 291 20 discriminator 1 view .LVU2365
	.loc 2 291 20 view .LVU2366
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:291:     if(!tick(c)) { MARK_SPAN(c,423,428); goto cleanup; }
	.loc 2 291 20 is_stmt 0 discriminator 1 view .LVU2367
	movdqa	xmm0, XMMWORD PTR .LC58[rip]	 # tmp755,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp755
	.loc 2 291 20 is_stmt 1 view .LVU2368
	.loc 2 291 42 view .LVU2369
	jmp	.L78	 #
.L538:
	.loc 2 288 20 discriminator 1 view .LVU2370
	.loc 2 288 20 discriminator 1 view .LVU2371
	.loc 2 288 20 discriminator 1 view .LVU2372
	.loc 2 288 20 view .LVU2373
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:288:     if(!tick(c)) { MARK_SPAN(c,420,421); goto cleanup; }
	.loc 2 288 20 is_stmt 0 discriminator 1 view .LVU2374
	movdqa	xmm0, XMMWORD PTR .LC57[rip]	 # tmp753,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp753
	.loc 2 288 20 is_stmt 1 view .LVU2375
	.loc 2 288 42 view .LVU2376
	jmp	.L78	 #
.L537:
	.loc 2 285 20 discriminator 1 view .LVU2377
	.loc 2 285 20 discriminator 1 view .LVU2378
	.loc 2 285 20 discriminator 1 view .LVU2379
	.loc 2 285 20 view .LVU2380
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:285:     if(!tick(c)) { MARK_SPAN(c,393,396); goto cleanup; }
	.loc 2 285 20 is_stmt 0 discriminator 1 view .LVU2381
	movdqa	xmm0, XMMWORD PTR .LC56[rip]	 # tmp751,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp751
	.loc 2 285 20 is_stmt 1 view .LVU2382
	.loc 2 285 42 view .LVU2383
	jmp	.L78	 #
.L536:
	.loc 2 282 20 discriminator 1 view .LVU2384
	.loc 2 282 20 discriminator 1 view .LVU2385
	.loc 2 282 20 discriminator 1 view .LVU2386
	.loc 2 282 20 view .LVU2387
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:282:     if(!tick(c)) { MARK_SPAN(c,405,406); goto cleanup; }
	.loc 2 282 20 is_stmt 0 discriminator 1 view .LVU2388
	movdqa	xmm0, XMMWORD PTR .LC55[rip]	 # tmp749,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp749
	.loc 2 282 20 is_stmt 1 view .LVU2389
	.loc 2 282 42 view .LVU2390
	jmp	.L78	 #
.L535:
	.loc 2 280 20 discriminator 1 view .LVU2391
	.loc 2 280 20 discriminator 1 view .LVU2392
	.loc 2 280 20 discriminator 1 view .LVU2393
	.loc 2 280 20 view .LVU2394
 # D:\ccl\docs\evidence\s3\assembly-01\cold.c:280:     if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
	.loc 2 280 20 is_stmt 0 discriminator 1 view .LVU2395
	movdqa	xmm0, XMMWORD PTR .LC48[rip]	 # tmp747,
	movups	XMMWORD PTR 456[rsp], xmm0	 # MEM <vector(2) long long unsigned int> [(long long unsigned int *)&c + 8B], tmp747
	.loc 2 280 20 is_stmt 1 view .LVU2396
	.loc 2 280 42 view .LVU2397
	jmp	.L78	 #
.LBE656:
.LBE666:
	.cfi_endproc
.LFE7032:
	.seh_endproc
	.section .rdata,"dr"
	.align 8
.LC2:
	.long	0
	.long	1104006501
	.align 16
.LC20:
	.quad	42
	.quad	43
	.align 16
.LC21:
	.quad	45
	.quad	51
	.align 16
.LC22:
	.quad	31
	.quad	34
	.align 16
.LC23:
	.quad	75
	.quad	79
	.align 16
.LC24:
	.quad	69
	.quad	74
	.align 16
.LC25:
	.quad	56
	.quad	59
	.align 16
.LC26:
	.quad	94
	.quad	95
	.align 16
.LC27:
	.quad	101
	.quad	107
	.align 16
.LC28:
	.quad	97
	.quad	100
	.align 16
.LC29:
	.quad	85
	.quad	88
	.align 16
.LC30:
	.quad	130
	.quad	136
	.align 16
.LC31:
	.quad	137
	.quad	138
	.align 16
.LC32:
	.quad	142
	.quad	143
	.align 16
.LC34:
	.quad	146
	.quad	147
	.align 16
.LC35:
	.quad	118
	.quad	121
	.align 16
.LC36:
	.quad	160
	.quad	163
	.align 16
.LC37:
	.quad	172
	.quad	173
	.align 16
.LC38:
	.quad	175
	.quad	180
	.align 16
.LC39:
	.quad	156
	.quad	159
	.align 16
.LC40:
	.quad	201
	.quad	202
	.align 16
.LC41:
	.quad	204
	.quad	210
	.align 16
.LC42:
	.quad	186
	.quad	189
	.align 16
.LC43:
	.quad	227
	.quad	228
	.align 16
.LC44:
	.quad	215
	.quad	218
	.align 16
.LC45:
	.quad	242
	.quad	243
	.align 16
.LC46:
	.quad	249
	.quad	255
	.align 16
.LC47:
	.quad	245
	.quad	248
	.align 16
.LC48:
	.quad	233
	.quad	236
	.align 16
.LC49:
	.quad	278
	.quad	284
	.align 16
.LC50:
	.quad	285
	.quad	286
	.align 16
.LC51:
	.quad	266
	.quad	269
	.align 16
.LC52:
	.quad	299
	.quad	304
	.align 16
.LC53:
	.quad	307
	.quad	308
	.align 16
.LC54:
	.quad	312
	.quad	313
	.align 16
.LC55:
	.quad	405
	.quad	406
	.align 16
.LC56:
	.quad	393
	.quad	396
	.align 16
.LC57:
	.quad	420
	.quad	421
	.align 16
.LC58:
	.quad	423
	.quad	428
	.align 16
.LC59:
	.quad	411
	.quad	414
	.align 16
.LC60:
	.quad	331
	.quad	334
	.align 16
.LC61:
	.quad	345
	.quad	350
	.align 16
.LC62:
	.quad	352
	.quad	357
	.align 16
.LC63:
	.quad	327
	.quad	330
	.align 16
.LC64:
	.quad	379
	.quad	384
	.align 16
.LC65:
	.quad	387
	.quad	388
	.align 16
.LC66:
	.quad	371
	.quad	376
	.align 16
.LC67:
	.quad	296
	.quad	298
	.align 16
.LC68:
	.quad	446
	.quad	451
	.align 16
.LC69:
	.quad	454
	.quad	462
	.align 16
.LC70:
	.quad	463
	.quad	464
	.align 16
.LC71:
	.quad	438
	.quad	443
	.align 16
.LC72:
	.quad	476
	.quad	481
	.align 16
.LC73:
	.quad	470
	.quad	475
	.align 16
.LC74:
	.quad	493
	.quad	498
	.align 16
.LC75:
	.quad	487
	.quad	492
	.text
.Letext0:
	.file 3 "D:/gcc/mingw64/x86_64-w64-mingw32/include/corecrt.h"
	.file 4 "D:/gcc/mingw64/x86_64-w64-mingw32/include/stdint.h"
	.file 5 "D:/gcc/mingw64/x86_64-w64-mingw32/include/stdio.h"
	.file 6 "D:/gcc/mingw64/x86_64-w64-mingw32/include/minwindef.h"
	.file 7 "D:/gcc/mingw64/x86_64-w64-mingw32/include/winnt.h"
	.file 8 "D:/gcc/mingw64/x86_64-w64-mingw32/include/profileapi.h"
	.file 9 "D:/gcc/mingw64/x86_64-w64-mingw32/include/string.h"
	.file 10 "D:/gcc/mingw64/x86_64-w64-mingw32/include/stdlib.h"
	.file 11 "D:/gcc/mingw64/x86_64-w64-mingw32/include/fenv.h"
	.file 12 "<built-in>"
	.section	.debug_info,"dr"
.Ldebug_info0:
	.long	0x3b3f
	.word	0x5
	.byte	0x1
	.byte	0x8
	.secrel32	.Ldebug_abbrev0
	.uleb128 0x39
	.ascii "GNU C11 14.2.0 -masm=intel -mtune=generic -march=x86-64 -g -O2 -std=c11 -fno-fast-math -ffp-contract=off -fexcess-precision=standard\0"
	.byte	0x1d
	.secrel32	.LASF0
	.secrel32	.LASF1
	.secrel32	.LLRL288
	.quad	0
	.secrel32	.Ldebug_line0
	.uleb128 0xb
	.byte	0x1
	.byte	0x6
	.ascii "char\0"
	.uleb128 0x3a
	.long	0xab
	.uleb128 0x14
	.ascii "size_t\0"
	.byte	0x3
	.byte	0x23
	.byte	0x2c
	.long	0xc7
	.uleb128 0xb
	.byte	0x8
	.byte	0x7
	.ascii "long long unsigned int\0"
	.uleb128 0xb
	.byte	0x8
	.byte	0x5
	.ascii "long long int\0"
	.uleb128 0xb
	.byte	0x2
	.byte	0x7
	.ascii "short unsigned int\0"
	.uleb128 0xb
	.byte	0x4
	.byte	0x5
	.ascii "int\0"
	.uleb128 0xb
	.byte	0x4
	.byte	0x5
	.ascii "long int\0"
	.uleb128 0xb
	.byte	0x4
	.byte	0x7
	.ascii "unsigned int\0"
	.uleb128 0xb
	.byte	0x10
	.byte	0x4
	.ascii "long double\0"
	.uleb128 0xb
	.byte	0x1
	.byte	0x6
	.ascii "signed char\0"
	.uleb128 0x14
	.ascii "uint8_t\0"
	.byte	0x4
	.byte	0x24
	.byte	0x19
	.long	0x159
	.uleb128 0xb
	.byte	0x1
	.byte	0x8
	.ascii "unsigned char\0"
	.uleb128 0xb
	.byte	0x2
	.byte	0x5
	.ascii "short int\0"
	.uleb128 0x14
	.ascii "int64_t\0"
	.byte	0x4
	.byte	0x29
	.byte	0x26
	.long	0xe1
	.uleb128 0x14
	.ascii "uint64_t\0"
	.byte	0x4
	.byte	0x2a
	.byte	0x30
	.long	0xc7
	.uleb128 0x3b
	.ascii "_iobuf\0"
	.byte	0x8
	.byte	0x5
	.byte	0x21
	.byte	0xa
	.long	0x1bf
	.uleb128 0x9
	.ascii "_Placeholder\0"
	.byte	0x5
	.byte	0x23
	.byte	0xb
	.long	0x1bf
	.byte	0
	.byte	0
	.uleb128 0x3c
	.byte	0x8
	.uleb128 0x14
	.ascii "FILE\0"
	.byte	0x5
	.byte	0x2f
	.byte	0x19
	.long	0x198
	.uleb128 0xb
	.byte	0x8
	.byte	0x4
	.ascii "double\0"
	.uleb128 0xb
	.byte	0x4
	.byte	0x4
	.ascii "float\0"
	.uleb128 0x15
	.long	0xb3
	.uleb128 0x2d
	.long	0x1e1
	.uleb128 0xb
	.byte	0x4
	.byte	0x7
	.ascii "long unsigned int\0"
	.uleb128 0x15
	.long	0xab
	.uleb128 0x14
	.ascii "WINBOOL\0"
	.byte	0x6
	.byte	0x7f
	.byte	0xd
	.long	0x108
	.uleb128 0x14
	.ascii "DWORD\0"
	.byte	0x6
	.byte	0x8d
	.byte	0x1d
	.long	0x1eb
	.uleb128 0x15
	.long	0x228
	.uleb128 0x3d
	.uleb128 0x27
	.ascii "LONG\0"
	.word	0x129
	.byte	0x14
	.long	0x10f
	.uleb128 0x27
	.ascii "LONGLONG\0"
	.word	0x1f4
	.byte	0x25
	.long	0xe1
	.uleb128 0x3e
	.byte	0x8
	.byte	0x7
	.word	0x204
	.byte	0x14
	.long	0x26c
	.uleb128 0x2e
	.ascii "LowPart\0"
	.word	0x205
	.long	0x215
	.uleb128 0x2f
	.secrel32	.LASF2
	.word	0x206
	.long	0x229
	.byte	0
	.uleb128 0x3f
	.byte	0x8
	.byte	0x7
	.word	0x208
	.byte	0x5
	.long	0x291
	.uleb128 0x2e
	.ascii "LowPart\0"
	.word	0x209
	.long	0x215
	.uleb128 0x2f
	.secrel32	.LASF2
	.word	0x20a
	.long	0x229
	.byte	0
	.uleb128 0x40
	.ascii "_LARGE_INTEGER\0"
	.byte	0x8
	.byte	0x7
	.word	0x203
	.byte	0x11
	.long	0x2cb
	.uleb128 0x41
	.long	0x247
	.uleb128 0x30
	.ascii "u\0"
	.word	0x20b
	.byte	0x7
	.long	0x26c
	.uleb128 0x30
	.ascii "QuadPart\0"
	.word	0x20d
	.byte	0xe
	.long	0x236
	.byte	0
	.uleb128 0x27
	.ascii "LARGE_INTEGER\0"
	.word	0x20e
	.byte	0x5
	.long	0x291
	.uleb128 0x15
	.long	0x2cb
	.uleb128 0xb
	.byte	0x2
	.byte	0x4
	.ascii "_Float16\0"
	.uleb128 0xb
	.byte	0x2
	.byte	0x4
	.ascii "__bf16\0"
	.uleb128 0x15
	.long	0x200
	.uleb128 0x2d
	.long	0x2fc
	.uleb128 0x22
	.byte	0x18
	.byte	0x14
	.long	0x335
	.uleb128 0x9
	.ascii "data\0"
	.byte	0x1
	.byte	0x14
	.byte	0x1b
	.long	0x335
	.byte	0
	.uleb128 0x9
	.ascii "len\0"
	.byte	0x1
	.byte	0x14
	.byte	0x28
	.long	0xb8
	.byte	0x8
	.uleb128 0x9
	.ascii "id\0"
	.byte	0x1
	.byte	0x14
	.byte	0x36
	.long	0x187
	.byte	0x10
	.byte	0
	.uleb128 0x15
	.long	0x177
	.uleb128 0x14
	.ascii "Buffer\0"
	.byte	0x1
	.byte	0x14
	.byte	0x3c
	.long	0x306
	.uleb128 0x22
	.byte	0x10
	.byte	0x15
	.long	0x36f
	.uleb128 0x9
	.ascii "buffer\0"
	.byte	0x1
	.byte	0x15
	.byte	0x1a
	.long	0x36f
	.byte	0
	.uleb128 0x9
	.ascii "owns\0"
	.byte	0x1
	.byte	0x15
	.byte	0x27
	.long	0x374
	.byte	0x8
	.byte	0
	.uleb128 0x15
	.long	0x33a
	.uleb128 0xb
	.byte	0x1
	.byte	0x2
	.ascii "_Bool\0"
	.uleb128 0x14
	.ascii "Ref\0"
	.byte	0x1
	.byte	0x15
	.byte	0x2f
	.long	0x349
	.uleb128 0x22
	.byte	0x10
	.byte	0x16
	.long	0x3ad
	.uleb128 0x9
	.ascii "start\0"
	.byte	0x1
	.byte	0x16
	.byte	0x19
	.long	0xb8
	.byte	0
	.uleb128 0x9
	.ascii "end\0"
	.byte	0x1
	.byte	0x16
	.byte	0x20
	.long	0xb8
	.byte	0x8
	.byte	0
	.uleb128 0x14
	.ascii "SourceSpan\0"
	.byte	0x1
	.byte	0x16
	.byte	0x27
	.long	0x389
	.uleb128 0x22
	.byte	0x18
	.byte	0x17
	.long	0x3f0
	.uleb128 0x42
	.secrel32	.LASF3
	.byte	0x1
	.byte	0x17
	.byte	0x17
	.long	0x374
	.byte	0
	.uleb128 0x9
	.ascii "id\0"
	.byte	0x1
	.byte	0x17
	.byte	0x2c
	.long	0x187
	.byte	0x8
	.uleb128 0x9
	.ascii "bytes\0"
	.byte	0x1
	.byte	0x17
	.byte	0x37
	.long	0xb8
	.byte	0x10
	.byte	0
	.uleb128 0x14
	.ascii "ResourceEvent\0"
	.byte	0x1
	.byte	0x17
	.byte	0x40
	.long	0x3c0
	.uleb128 0x43
	.long	0x164a8
	.byte	0x1
	.byte	0x22
	.byte	0x9
	.long	0x5d3
	.uleb128 0x9
	.ascii "fault\0"
	.byte	0x1
	.byte	0x23
	.byte	0x11
	.long	0x1e1
	.byte	0
	.uleb128 0x9
	.ascii "span_start\0"
	.byte	0x1
	.byte	0x23
	.byte	0x1f
	.long	0xb8
	.byte	0x8
	.uleb128 0x9
	.ascii "span_end\0"
	.byte	0x1
	.byte	0x23
	.byte	0x2b
	.long	0xb8
	.byte	0x10
	.uleb128 0x9
	.ascii "depth_limit\0"
	.byte	0x1
	.byte	0x24
	.byte	0xc
	.long	0xb8
	.byte	0x18
	.uleb128 0x9
	.ascii "trace_len\0"
	.byte	0x1
	.byte	0x24
	.byte	0x19
	.long	0xb8
	.byte	0x20
	.uleb128 0x9
	.ascii "event_len\0"
	.byte	0x1
	.byte	0x24
	.byte	0x24
	.long	0xb8
	.byte	0x28
	.uleb128 0x9
	.ascii "record_events\0"
	.byte	0x1
	.byte	0x24
	.byte	0x34
	.long	0x374
	.byte	0x30
	.uleb128 0x9
	.ascii "trace\0"
	.byte	0x1
	.byte	0x25
	.byte	0x10
	.long	0x5d3
	.byte	0x38
	.uleb128 0xd
	.ascii "events\0"
	.byte	0x25
	.byte	0x29
	.long	0x5e3
	.word	0x438
	.uleb128 0xd
	.ascii "steps\0"
	.byte	0x26
	.byte	0xe
	.long	0x187
	.word	0x6438
	.uleb128 0xd
	.ascii "step_limit\0"
	.byte	0x26
	.byte	0x15
	.long	0x187
	.word	0x6440
	.uleb128 0xd
	.ascii "next_id\0"
	.byte	0x26
	.byte	0x21
	.long	0x187
	.word	0x6448
	.uleb128 0xd
	.ascii "quota\0"
	.byte	0x27
	.byte	0xc
	.long	0xb8
	.word	0x6450
	.uleb128 0xd
	.ascii "attempts\0"
	.byte	0x27
	.byte	0x13
	.long	0xb8
	.word	0x6458
	.uleb128 0xd
	.ascii "fail_allocation\0"
	.byte	0x27
	.byte	0x1d
	.long	0xb8
	.word	0x6460
	.uleb128 0xd
	.ascii "allocations\0"
	.byte	0x27
	.byte	0x2e
	.long	0xb8
	.word	0x6468
	.uleb128 0xd
	.ascii "live_buffers\0"
	.byte	0x27
	.byte	0x3b
	.long	0xb8
	.word	0x6470
	.uleb128 0xd
	.ascii "live_bytes\0"
	.byte	0x27
	.byte	0x49
	.long	0xb8
	.word	0x6478
	.uleb128 0xd
	.ascii "peak_bytes\0"
	.byte	0x28
	.byte	0xc
	.long	0xb8
	.word	0x6480
	.uleb128 0xd
	.ascii "freed\0"
	.byte	0x28
	.byte	0x18
	.long	0xb8
	.word	0x6488
	.uleb128 0xd
	.ascii "copied\0"
	.byte	0x28
	.byte	0x1f
	.long	0xb8
	.word	0x6490
	.uleb128 0xd
	.ascii "output_limit\0"
	.byte	0x28
	.byte	0x27
	.long	0xb8
	.word	0x6498
	.uleb128 0xd
	.ascii "output_len\0"
	.byte	0x28
	.byte	0x35
	.long	0xb8
	.word	0x64a0
	.uleb128 0xd
	.ascii "output\0"
	.byte	0x29
	.byte	0xa
	.long	0x5f4
	.word	0x64a8
	.byte	0
	.uleb128 0x23
	.long	0x3ad
	.long	0x5e3
	.uleb128 0x31
	.long	0xc7
	.byte	0x3f
	.byte	0
	.uleb128 0x23
	.long	0x3f0
	.long	0x5f4
	.uleb128 0x32
	.long	0xc7
	.word	0x3ff
	.byte	0
	.uleb128 0x23
	.long	0xab
	.long	0x605
	.uleb128 0x32
	.long	0xc7
	.word	0xffff
	.byte	0
	.uleb128 0x14
	.ascii "Context\0"
	.byte	0x1
	.byte	0x2a
	.byte	0x3
	.long	0x406
	.uleb128 0x1a
	.ascii "fwrite\0"
	.byte	0x5
	.word	0x2ba
	.byte	0x12
	.long	0xb8
	.long	0x63e
	.uleb128 0x8
	.long	0x223
	.uleb128 0x8
	.long	0xc7
	.uleb128 0x8
	.long	0xc7
	.uleb128 0x8
	.long	0x63e
	.byte	0
	.uleb128 0x15
	.long	0x1c1
	.uleb128 0x1b
	.ascii "__acrt_iob_func\0"
	.byte	0x5
	.byte	0x65
	.byte	0x17
	.long	0x63e
	.long	0x665
	.uleb128 0x8
	.long	0x11b
	.byte	0
	.uleb128 0x1a
	.ascii "putchar\0"
	.byte	0x5
	.word	0x2ce
	.byte	0xf
	.long	0x108
	.long	0x680
	.uleb128 0x8
	.long	0x108
	.byte	0
	.uleb128 0x1a
	.ascii "printf\0"
	.byte	0x5
	.word	0x201
	.byte	0xf
	.long	0x108
	.long	0x69b
	.uleb128 0x8
	.long	0x1e1
	.uleb128 0x33
	.byte	0
	.uleb128 0x1b
	.ascii "QueryPerformanceFrequency\0"
	.byte	0x8
	.byte	0x11
	.byte	0x1d
	.long	0x205
	.long	0x6c7
	.uleb128 0x8
	.long	0x2e1
	.byte	0
	.uleb128 0x1b
	.ascii "QueryPerformanceCounter\0"
	.byte	0x8
	.byte	0x10
	.byte	0x1d
	.long	0x205
	.long	0x6f1
	.uleb128 0x8
	.long	0x2e1
	.byte	0
	.uleb128 0x1b
	.ascii "memcpy\0"
	.byte	0x9
	.byte	0x32
	.byte	0x12
	.long	0x1bf
	.long	0x714
	.uleb128 0x8
	.long	0x1bf
	.uleb128 0x8
	.long	0x223
	.uleb128 0x8
	.long	0xc7
	.byte	0
	.uleb128 0x1b
	.ascii "strlen\0"
	.byte	0x9
	.byte	0x40
	.byte	0x12
	.long	0xb8
	.long	0x72d
	.uleb128 0x8
	.long	0x1e1
	.byte	0
	.uleb128 0x1a
	.ascii "snprintf\0"
	.byte	0x5
	.word	0x334
	.byte	0x7
	.long	0x108
	.long	0x754
	.uleb128 0x8
	.long	0x200
	.uleb128 0x8
	.long	0xc7
	.uleb128 0x8
	.long	0x1e1
	.uleb128 0x33
	.byte	0
	.uleb128 0x44
	.ascii "free\0"
	.byte	0xa
	.word	0x219
	.byte	0x10
	.long	0x768
	.uleb128 0x8
	.long	0x1bf
	.byte	0
	.uleb128 0x1a
	.ascii "calloc\0"
	.byte	0xa
	.word	0x218
	.byte	0x11
	.long	0x1bf
	.long	0x787
	.uleb128 0x8
	.long	0xc7
	.uleb128 0x8
	.long	0xc7
	.byte	0
	.uleb128 0x1a
	.ascii "malloc\0"
	.byte	0xa
	.word	0x21a
	.byte	0x11
	.long	0x1bf
	.long	0x7a1
	.uleb128 0x8
	.long	0xc7
	.byte	0
	.uleb128 0x1b
	.ascii "strcmp\0"
	.byte	0x9
	.byte	0x3f
	.byte	0xf
	.long	0x108
	.long	0x7bf
	.uleb128 0x8
	.long	0x1e1
	.uleb128 0x8
	.long	0x1e1
	.byte	0
	.uleb128 0x1a
	.ascii "strtoull\0"
	.byte	0xa
	.word	0x2e3
	.byte	0x31
	.long	0xc7
	.long	0x7e5
	.uleb128 0x8
	.long	0x1e6
	.uleb128 0x8
	.long	0x301
	.uleb128 0x8
	.long	0x108
	.byte	0
	.uleb128 0x1b
	.ascii "fesetround\0"
	.byte	0xb
	.byte	0x8b
	.byte	0x14
	.long	0x108
	.long	0x802
	.uleb128 0x8
	.long	0x108
	.byte	0
	.uleb128 0x45
	.ascii "main\0"
	.byte	0x2
	.word	0x1ad
	.byte	0x5
	.long	0x108
	.quad	.LFB7032
	.quad	.LFE7032-.LFB7032
	.uleb128 0x1
	.byte	0x9c
	.long	0x2a35
	.uleb128 0x34
	.ascii "argc\0"
	.byte	0xe
	.long	0x108
	.secrel32	.LLST76
	.secrel32	.LVUS76
	.uleb128 0x34
	.ascii "argv\0"
	.byte	0x1a
	.long	0x2fc
	.secrel32	.LLST77
	.secrel32	.LVUS77
	.uleb128 0x46
	.ascii "c\0"
	.byte	0x2
	.word	0x1ad
	.byte	0x2a
	.long	0x605
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182848
	.uleb128 0x35
	.ascii "start\0"
	.word	0x1ae
	.byte	0x22
	.long	0x1ce
	.secrel32	.LLST78
	.secrel32	.LVUS78
	.uleb128 0x47
	.ascii "unit\0"
	.byte	0x2
	.word	0x1ae
	.byte	0x3a
	.long	0x149
	.uleb128 0x35
	.ascii "elapsed\0"
	.word	0x1b0
	.byte	0x8
	.long	0x1ce
	.secrel32	.LLST79
	.secrel32	.LVUS79
	.uleb128 0x16
	.long	0x2f7f
	.quad	.LBI455
	.word	.LVU329
	.secrel32	.LLRL80
	.word	0x1ad
	.byte	0x2c
	.long	0x90f
	.uleb128 0x11
	.secrel32	.LLRL80
	.uleb128 0x5
	.long	0x2f97
	.secrel32	.LLST81
	.secrel32	.LVUS81
	.uleb128 0x2
	.quad	.LVL86
	.long	0x3ad1
	.long	0x8ea
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x7f
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x1
	.byte	0x30
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0xc
	.long	0x164a8
	.byte	0
	.uleb128 0xe
	.quad	.LVL87
	.long	0x3aea
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7f
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0xc
	.long	0x164a8
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x16
	.long	0x2f22
	.quad	.LBI459
	.word	.LVU341
	.secrel32	.LLRL82
	.word	0x1ad
	.byte	0x3f
	.long	0xa79
	.uleb128 0x3
	.long	0x2f36
	.secrel32	.LLST83
	.secrel32	.LVUS83
	.uleb128 0x3
	.long	0x2f40
	.secrel32	.LLST84
	.secrel32	.LVUS84
	.uleb128 0x3
	.long	0x2f4d
	.secrel32	.LLST85
	.secrel32	.LVUS85
	.uleb128 0x28
	.long	0x2f5a
	.secrel32	.LLRL82
	.uleb128 0x5
	.long	0x2f5b
	.secrel32	.LLST86
	.secrel32	.LVUS86
	.uleb128 0x28
	.long	0x2f65
	.secrel32	.LLRL87
	.uleb128 0xf
	.long	0x2f66
	.uleb128 0x4
	.byte	0x91
	.sleb128 -91536
	.uleb128 0x5
	.long	0x2f72
	.secrel32	.LLST88
	.secrel32	.LVUS88
	.uleb128 0x2
	.quad	.LVL95
	.long	0x7bf
	.long	0x9a3
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7f
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x1
	.byte	0x3a
	.byte	0
	.uleb128 0x2
	.quad	.LVL98
	.long	0x7a1
	.long	0x9c1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7d
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL99
	.long	0x7a1
	.long	0x9e6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC13
	.byte	0
	.uleb128 0x2
	.quad	.LVL133
	.long	0x7a1
	.long	0xa0b
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC14
	.byte	0
	.uleb128 0x2
	.quad	.LVL134
	.long	0x7a1
	.long	0xa30
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC15
	.byte	0
	.uleb128 0x2
	.quad	.LVL138
	.long	0x7a1
	.long	0xa55
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC16
	.byte	0
	.uleb128 0xe
	.quad	.LVL139
	.long	0x7a1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC17
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x16
	.long	0x380f
	.quad	.LBI471
	.word	.LVU391
	.secrel32	.LLRL89
	.word	0x1af
	.byte	0x16
	.long	0xaae
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST90
	.secrel32	.LVUS90
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST91
	.secrel32	.LVUS91
	.byte	0
	.uleb128 0x16
	.long	0x2ea1
	.quad	.LBI474
	.word	.LVU402
	.secrel32	.LLRL92
	.word	0x1b0
	.byte	0x20
	.long	0xe1f
	.uleb128 0x3
	.long	0x2eb3
	.secrel32	.LLST93
	.secrel32	.LVUS93
	.uleb128 0x3
	.long	0x2ebd
	.secrel32	.LLST94
	.secrel32	.LVUS94
	.uleb128 0x11
	.secrel32	.LLRL92
	.uleb128 0x5
	.long	0x2ecd
	.secrel32	.LLST95
	.secrel32	.LVUS95
	.uleb128 0x24
	.long	0x2edb
	.secrel32	.LLRL96
	.long	0xb9d
	.uleb128 0x5
	.long	0x2ee0
	.secrel32	.LLST97
	.secrel32	.LVUS97
	.uleb128 0x5
	.long	0x2eee
	.secrel32	.LLST98
	.secrel32	.LVUS98
	.uleb128 0x2
	.quad	.LVL163
	.long	0x665
	.long	0xb33
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x8
	.byte	0x22
	.byte	0
	.uleb128 0x2
	.quad	.LVL164
	.long	0x643
	.long	0xb4a
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x1
	.byte	0x31
	.byte	0
	.uleb128 0x2
	.quad	.LVL165
	.long	0x615
	.long	0xb70
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x5
	.byte	0x75
	.sleb128 0
	.byte	0x76
	.sleb128 0
	.byte	0x22
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x1
	.byte	0x31
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x2
	.byte	0x73
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL166
	.long	0x665
	.long	0xb88
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x8
	.byte	0x22
	.byte	0
	.uleb128 0xe
	.quad	.LVL176
	.long	0x665
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x8
	.byte	0x2c
	.byte	0
	.byte	0
	.uleb128 0x36
	.long	0x2ef9
	.quad	.LBB478
	.quad	.LBE478-.LBB478
	.long	0xbd8
	.uleb128 0x5
	.long	0x2efe
	.secrel32	.LLST99
	.secrel32	.LVUS99
	.uleb128 0xe
	.quad	.LVL119
	.long	0x680
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0x24
	.long	0x2f09
	.secrel32	.LLRL100
	.long	0xd30
	.uleb128 0x5
	.long	0x2f0a
	.secrel32	.LLST101
	.secrel32	.LVUS101
	.uleb128 0x28
	.long	0x2f14
	.secrel32	.LLRL102
	.uleb128 0x5
	.long	0x2f15
	.secrel32	.LLST103
	.secrel32	.LVUS103
	.uleb128 0x2
	.quad	.LVL125
	.long	0x680
	.long	0xc3a
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x9
	.byte	0x3
	.quad	.LC86
	.byte	0
	.uleb128 0x2
	.quad	.LVL126
	.long	0x680
	.long	0xc5f
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC87
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL127
	.long	0x665
	.long	0xc77
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x8
	.byte	0x22
	.byte	0
	.uleb128 0x2
	.quad	.LVL130
	.long	0x680
	.long	0xca9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC8
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x9
	.byte	0x3
	.quad	.LC86
	.byte	0
	.uleb128 0x2
	.quad	.LVL131
	.long	0x680
	.long	0xcce
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC87
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL158
	.long	0x680
	.long	0xd00
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC8
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x9
	.byte	0x3
	.quad	.LC84
	.byte	0
	.uleb128 0xe
	.quad	.LVL160
	.long	0x680
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x9
	.byte	0x3
	.quad	.LC9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x9
	.byte	0x3
	.quad	.LC84
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x2
	.quad	.LVL109
	.long	0x680
	.long	0xd4f
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC76
	.byte	0
	.uleb128 0x2
	.quad	.LVL115
	.long	0x680
	.long	0xd6e
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC77
	.byte	0
	.uleb128 0x2
	.quad	.LVL116
	.long	0x680
	.long	0xd8d
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC78
	.byte	0
	.uleb128 0x2
	.quad	.LVL121
	.long	0x680
	.long	0xdac
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC79
	.byte	0
	.uleb128 0x2
	.quad	.LVL122
	.long	0x680
	.long	0xdcb
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC82
	.byte	0
	.uleb128 0x2
	.quad	.LVL171
	.long	0x3b03
	.long	0xde3
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x8
	.byte	0x5d
	.byte	0
	.uleb128 0x2
	.quad	.LVL172
	.long	0x3b1e
	.long	0xe02
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC83
	.byte	0
	.uleb128 0xe
	.quad	.LVL182
	.long	0x680
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x9
	.byte	0x3
	.quad	.LC81
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x16
	.long	0x2a35
	.quad	.LBI498
	.word	.LVU506
	.secrel32	.LLRL104
	.word	0x1af
	.byte	0x36
	.long	0x29f6
	.uleb128 0x3
	.long	0x2a4f
	.secrel32	.LLST105
	.secrel32	.LVUS105
	.uleb128 0x3
	.long	0x2a5d
	.secrel32	.LLST105
	.secrel32	.LVUS105
	.uleb128 0x3
	.long	0x2a70
	.secrel32	.LLST105
	.secrel32	.LVUS105
	.uleb128 0x3
	.long	0x2a45
	.secrel32	.LLST108
	.secrel32	.LVUS108
	.uleb128 0x3
	.long	0x2a81
	.secrel32	.LLST109
	.secrel32	.LVUS109
	.uleb128 0x11
	.secrel32	.LLRL104
	.uleb128 0x5
	.long	0x2a90
	.secrel32	.LLST110
	.secrel32	.LVUS110
	.uleb128 0x5
	.long	0x2a9b
	.secrel32	.LLST111
	.secrel32	.LVUS111
	.uleb128 0xf
	.long	0x2aa6
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183104
	.uleb128 0xf
	.long	0x2ab1
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183088
	.uleb128 0xf
	.long	0x2abc
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183072
	.uleb128 0x5
	.long	0x2ac7
	.secrel32	.LLST112
	.secrel32	.LVUS112
	.uleb128 0xf
	.long	0x2ad2
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183056
	.uleb128 0x5
	.long	0x2add
	.secrel32	.LLST113
	.secrel32	.LVUS113
	.uleb128 0x5
	.long	0x2ae8
	.secrel32	.LLST114
	.secrel32	.LVUS114
	.uleb128 0x5
	.long	0x2af3
	.secrel32	.LLST115
	.secrel32	.LVUS115
	.uleb128 0xf
	.long	0x2afe
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183040
	.uleb128 0x5
	.long	0x2b0a
	.secrel32	.LLST116
	.secrel32	.LVUS116
	.uleb128 0x5
	.long	0x2b16
	.secrel32	.LLST117
	.secrel32	.LVUS117
	.uleb128 0x5
	.long	0x2b22
	.secrel32	.LLST118
	.secrel32	.LVUS118
	.uleb128 0x5
	.long	0x2b2e
	.secrel32	.LLST119
	.secrel32	.LVUS119
	.uleb128 0x5
	.long	0x2b3a
	.secrel32	.LLST120
	.secrel32	.LVUS120
	.uleb128 0x5
	.long	0x2b46
	.secrel32	.LLST121
	.secrel32	.LVUS121
	.uleb128 0xf
	.long	0x2b52
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183024
	.uleb128 0x5
	.long	0x2b5e
	.secrel32	.LLST122
	.secrel32	.LVUS122
	.uleb128 0x5
	.long	0x2b6a
	.secrel32	.LLST123
	.secrel32	.LVUS123
	.uleb128 0x5
	.long	0x2b76
	.secrel32	.LLST124
	.secrel32	.LVUS124
	.uleb128 0x5
	.long	0x2b82
	.secrel32	.LLST125
	.secrel32	.LVUS125
	.uleb128 0x5
	.long	0x2b8e
	.secrel32	.LLST126
	.secrel32	.LVUS126
	.uleb128 0x5
	.long	0x2b9a
	.secrel32	.LLST127
	.secrel32	.LVUS127
	.uleb128 0x5
	.long	0x2ba6
	.secrel32	.LLST128
	.secrel32	.LVUS128
	.uleb128 0x5
	.long	0x2bb2
	.secrel32	.LLST129
	.secrel32	.LVUS129
	.uleb128 0xf
	.long	0x2bbe
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183008
	.uleb128 0x5
	.long	0x2bca
	.secrel32	.LLST130
	.secrel32	.LVUS130
	.uleb128 0x5
	.long	0x2bd6
	.secrel32	.LLST131
	.secrel32	.LVUS131
	.uleb128 0xf
	.long	0x2be2
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182992
	.uleb128 0x5
	.long	0x2bee
	.secrel32	.LLST132
	.secrel32	.LVUS132
	.uleb128 0x5
	.long	0x2bfa
	.secrel32	.LLST133
	.secrel32	.LVUS133
	.uleb128 0x5
	.long	0x2c06
	.secrel32	.LLST134
	.secrel32	.LVUS134
	.uleb128 0xf
	.long	0x2c12
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182976
	.uleb128 0x5
	.long	0x2c1e
	.secrel32	.LLST135
	.secrel32	.LVUS135
	.uleb128 0x5
	.long	0x2c2a
	.secrel32	.LLST136
	.secrel32	.LVUS136
	.uleb128 0x5
	.long	0x2c36
	.secrel32	.LLST137
	.secrel32	.LVUS137
	.uleb128 0x5
	.long	0x2c42
	.secrel32	.LLST138
	.secrel32	.LVUS138
	.uleb128 0x5
	.long	0x2c4e
	.secrel32	.LLST139
	.secrel32	.LVUS139
	.uleb128 0x5
	.long	0x2c5a
	.secrel32	.LLST140
	.secrel32	.LVUS140
	.uleb128 0x5
	.long	0x2c66
	.secrel32	.LLST141
	.secrel32	.LVUS141
	.uleb128 0xf
	.long	0x2c72
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182960
	.uleb128 0x5
	.long	0x2c7e
	.secrel32	.LLST142
	.secrel32	.LVUS142
	.uleb128 0x5
	.long	0x2c8a
	.secrel32	.LLST143
	.secrel32	.LVUS143
	.uleb128 0x5
	.long	0x2c96
	.secrel32	.LLST144
	.secrel32	.LVUS144
	.uleb128 0x5
	.long	0x2ca2
	.secrel32	.LLST145
	.secrel32	.LVUS145
	.uleb128 0x5
	.long	0x2cae
	.secrel32	.LLST146
	.secrel32	.LVUS146
	.uleb128 0x5
	.long	0x2cba
	.secrel32	.LLST147
	.secrel32	.LVUS147
	.uleb128 0x5
	.long	0x2cc6
	.secrel32	.LLST148
	.secrel32	.LVUS148
	.uleb128 0x5
	.long	0x2cd2
	.secrel32	.LLST149
	.secrel32	.LVUS149
	.uleb128 0x5
	.long	0x2cde
	.secrel32	.LLST150
	.secrel32	.LVUS150
	.uleb128 0x5
	.long	0x2cea
	.secrel32	.LLST151
	.secrel32	.LVUS151
	.uleb128 0x5
	.long	0x2cf6
	.secrel32	.LLST152
	.secrel32	.LVUS152
	.uleb128 0x5
	.long	0x2d02
	.secrel32	.LLST153
	.secrel32	.LVUS153
	.uleb128 0x5
	.long	0x2d0e
	.secrel32	.LLST154
	.secrel32	.LVUS154
	.uleb128 0x5
	.long	0x2d1a
	.secrel32	.LLST155
	.secrel32	.LVUS155
	.uleb128 0x5
	.long	0x2d26
	.secrel32	.LLST156
	.secrel32	.LVUS156
	.uleb128 0xf
	.long	0x2d32
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182944
	.uleb128 0x5
	.long	0x2d3e
	.secrel32	.LLST157
	.secrel32	.LVUS157
	.uleb128 0x5
	.long	0x2d4a
	.secrel32	.LLST158
	.secrel32	.LVUS158
	.uleb128 0x5
	.long	0x2d56
	.secrel32	.LLST159
	.secrel32	.LVUS159
	.uleb128 0x5
	.long	0x2d62
	.secrel32	.LLST160
	.secrel32	.LVUS160
	.uleb128 0x5
	.long	0x2d6e
	.secrel32	.LLST161
	.secrel32	.LVUS161
	.uleb128 0x5
	.long	0x2d7a
	.secrel32	.LLST162
	.secrel32	.LVUS162
	.uleb128 0x5
	.long	0x2d86
	.secrel32	.LLST163
	.secrel32	.LVUS163
	.uleb128 0x5
	.long	0x2d92
	.secrel32	.LLST164
	.secrel32	.LVUS164
	.uleb128 0x5
	.long	0x2d9e
	.secrel32	.LLST165
	.secrel32	.LVUS165
	.uleb128 0x5
	.long	0x2daa
	.secrel32	.LLST166
	.secrel32	.LVUS166
	.uleb128 0xf
	.long	0x2db6
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182928
	.uleb128 0xf
	.long	0x2dc1
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182912
	.uleb128 0x5
	.long	0x2dcc
	.secrel32	.LLST167
	.secrel32	.LVUS167
	.uleb128 0x5
	.long	0x2dd7
	.secrel32	.LLST168
	.secrel32	.LVUS168
	.uleb128 0xf
	.long	0x2de2
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182896
	.uleb128 0x5
	.long	0x2ded
	.secrel32	.LLST169
	.secrel32	.LVUS169
	.uleb128 0x5
	.long	0x2df8
	.secrel32	.LLST170
	.secrel32	.LVUS170
	.uleb128 0x5
	.long	0x2e03
	.secrel32	.LLST171
	.secrel32	.LVUS171
	.uleb128 0x5
	.long	0x2e0e
	.secrel32	.LLST172
	.secrel32	.LVUS172
	.uleb128 0x5
	.long	0x2e19
	.secrel32	.LLST173
	.secrel32	.LVUS173
	.uleb128 0x12
	.long	0x2e24
	.quad	.L78
	.uleb128 0x12
	.long	0x2e2f
	.quad	.LDL1
	.uleb128 0x12
	.long	0x2e34
	.quad	.L97
	.uleb128 0x12
	.long	0x2e39
	.quad	.LDL2
	.uleb128 0x12
	.long	0x2e3e
	.quad	.LDL3
	.uleb128 0x12
	.long	0x2e43
	.quad	.L137
	.uleb128 0x12
	.long	0x2e48
	.quad	.LDL4
	.uleb128 0x12
	.long	0x2e4d
	.quad	.LDL6
	.uleb128 0x12
	.long	0x2e53
	.quad	.LDL5
	.uleb128 0x48
	.long	0x2e59
	.uleb128 0x12
	.long	0x2e5f
	.quad	.L160
	.uleb128 0x12
	.long	0x2e66
	.quad	.L154
	.uleb128 0x12
	.long	0x2e6c
	.quad	.LDL7
	.uleb128 0x12
	.long	0x2e73
	.quad	.LDL8
	.uleb128 0xc
	.long	0x380f
	.quad	.LBI500
	.word	.LVU613
	.secrel32	.LLRL174
	.byte	0x2
	.byte	0x53
	.byte	0x51
	.long	0x132e
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST175
	.secrel32	.LVUS175
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST176
	.secrel32	.LVUS176
	.byte	0
	.uleb128 0x36
	.long	0x2e7a
	.quad	.LBB506
	.quad	.LBE506-.LBB506
	.long	0x13aa
	.uleb128 0x5
	.long	0x2e7f
	.secrel32	.LLST177
	.secrel32	.LVUS177
	.uleb128 0x18
	.long	0x32b2
	.quad	.LBI507
	.word	.LVU742
	.quad	.LBB507
	.quad	.LBE507-.LBB507
	.byte	0x2
	.byte	0x60
	.byte	0x5a
	.long	0x1395
	.uleb128 0x3
	.long	0x32cc
	.secrel32	.LLST178
	.secrel32	.LVUS178
	.uleb128 0x5
	.long	0x32d9
	.secrel32	.LLST179
	.secrel32	.LVUS179
	.byte	0
	.uleb128 0xe
	.quad	.LVL200
	.long	0x37b7
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0xc
	.long	0x3533
	.quad	.LBI509
	.word	.LVU765
	.secrel32	.LLRL180
	.byte	0x2
	.byte	0x63
	.byte	0x5
	.long	0x13e5
	.uleb128 0x3
	.long	0x3548
	.secrel32	.LLST181
	.secrel32	.LVUS181
	.uleb128 0x11
	.secrel32	.LLRL180
	.uleb128 0x5
	.long	0x3555
	.secrel32	.LLST182
	.secrel32	.LVUS182
	.byte	0
	.byte	0
	.uleb128 0x18
	.long	0x350e
	.quad	.LBI517
	.word	.LVU796
	.quad	.LBB517
	.quad	.LBE517-.LBB517
	.byte	0x2
	.byte	0x66
	.byte	0x5
	.long	0x1419
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST183
	.secrel32	.LVUS183
	.byte	0
	.uleb128 0xc
	.long	0x30f9
	.quad	.LBI519
	.word	.LVU820
	.secrel32	.LLRL184
	.byte	0x2
	.byte	0x6a
	.byte	0x5
	.long	0x1527
	.uleb128 0x3
	.long	0x3119
	.secrel32	.LLST185
	.secrel32	.LVUS185
	.uleb128 0x3
	.long	0x310f
	.secrel32	.LLST186
	.secrel32	.LVUS186
	.uleb128 0x11
	.secrel32	.LLRL184
	.uleb128 0x5
	.long	0x312a
	.secrel32	.LLST187
	.secrel32	.LVUS187
	.uleb128 0x24
	.long	0x3134
	.secrel32	.LLRL188
	.long	0x1508
	.uleb128 0x5
	.long	0x3135
	.secrel32	.LLST189
	.secrel32	.LVUS189
	.uleb128 0x10
	.long	0x37b7
	.quad	.LBI522
	.word	.LVU851
	.secrel32	.LLRL190
	.byte	0x84
	.byte	0xd
	.uleb128 0x3
	.long	0x37c8
	.secrel32	.LLST191
	.secrel32	.LVUS191
	.uleb128 0x1c
	.long	0x37b7
	.quad	.LBI524
	.word	.LVU856
	.quad	.LBB524
	.quad	.LBE524-.LBB524
	.byte	0x3c
	.byte	0xd
	.uleb128 0x3
	.long	0x37c8
	.secrel32	.LLST192
	.secrel32	.LVUS192
	.uleb128 0x1c
	.long	0x380f
	.quad	.LBI526
	.word	.LVU858
	.quad	.LBB526
	.quad	.LBE526-.LBB526
	.byte	0x3e
	.byte	0x24
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST193
	.secrel32	.LVUS193
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST194
	.secrel32	.LVUS194
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0xe
	.quad	.LVL216
	.long	0x32e4
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0xc
	.long	0x3533
	.quad	.LBI533
	.word	.LVU876
	.secrel32	.LLRL195
	.byte	0x2
	.byte	0x6e
	.byte	0x5
	.long	0x1562
	.uleb128 0x3
	.long	0x3548
	.secrel32	.LLST196
	.secrel32	.LVUS196
	.uleb128 0x11
	.secrel32	.LLRL195
	.uleb128 0x5
	.long	0x3555
	.secrel32	.LLST197
	.secrel32	.LVUS197
	.byte	0
	.byte	0
	.uleb128 0x18
	.long	0x350e
	.quad	.LBI537
	.word	.LVU916
	.quad	.LBB537
	.quad	.LBE537-.LBB537
	.byte	0x2
	.byte	0x74
	.byte	0x5
	.long	0x1596
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST198
	.secrel32	.LVUS198
	.byte	0
	.uleb128 0xc
	.long	0x350e
	.quad	.LBI539
	.word	.LVU993
	.secrel32	.LLRL199
	.byte	0x2
	.byte	0x8a
	.byte	0x5
	.long	0x15be
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST200
	.secrel32	.LVUS200
	.byte	0
	.uleb128 0xc
	.long	0x3234
	.quad	.LBI543
	.word	.LVU1045
	.secrel32	.LLRL201
	.byte	0x2
	.byte	0x99
	.byte	0xb
	.long	0x1643
	.uleb128 0x3
	.long	0x3248
	.secrel32	.LLST202
	.secrel32	.LVUS202
	.uleb128 0x3
	.long	0x3252
	.secrel32	.LLST203
	.secrel32	.LVUS203
	.uleb128 0x3
	.long	0x325c
	.secrel32	.LLST204
	.secrel32	.LVUS204
	.uleb128 0x11
	.secrel32	.LLRL201
	.uleb128 0x5
	.long	0x3266
	.secrel32	.LLST205
	.secrel32	.LVUS205
	.uleb128 0x10
	.long	0x380f
	.quad	.LBI545
	.word	.LVU1052
	.secrel32	.LLRL206
	.byte	0x74
	.byte	0x38
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST207
	.secrel32	.LVUS207
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST208
	.secrel32	.LVUS208
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x18
	.long	0x3273
	.quad	.LBI553
	.word	.LVU1079
	.quad	.LBB553
	.quad	.LBE553-.LBB553
	.byte	0x2
	.byte	0xa0
	.byte	0xb
	.long	0x16ec
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST209
	.secrel32	.LVUS209
	.uleb128 0x3
	.long	0x3291
	.secrel32	.LLST210
	.secrel32	.LVUS210
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST211
	.secrel32	.LVUS211
	.uleb128 0x5
	.long	0x32a5
	.secrel32	.LLST212
	.secrel32	.LVUS212
	.uleb128 0x37
	.long	0x3273
	.quad	.LBB555
	.quad	.LBE555-.LBB555
	.byte	0x6d
	.byte	0x10
	.uleb128 0xa
	.long	0x3291
	.uleb128 0xa
	.long	0x329b
	.uleb128 0xa
	.long	0x3287
	.uleb128 0x29
	.long	0x32a5
	.uleb128 0x37
	.long	0x380f
	.quad	.LBB557
	.quad	.LBE557-.LBB557
	.byte	0x6e
	.byte	0x38
	.uleb128 0xa
	.long	0x381a
	.uleb128 0xa
	.long	0x3824
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0xc
	.long	0x350e
	.quad	.LBI559
	.word	.LVU1100
	.secrel32	.LLRL213
	.byte	0x2
	.byte	0xa6
	.byte	0x5
	.long	0x1714
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST214
	.secrel32	.LVUS214
	.byte	0
	.uleb128 0xc
	.long	0x3141
	.quad	.LBI563
	.word	.LVU1133
	.secrel32	.LLRL215
	.byte	0x2
	.byte	0xb0
	.byte	0x5
	.long	0x1815
	.uleb128 0x3
	.long	0x3159
	.secrel32	.LLST216
	.secrel32	.LVUS216
	.uleb128 0x3
	.long	0x314f
	.secrel32	.LLST217
	.secrel32	.LVUS217
	.uleb128 0x3
	.long	0x3163
	.secrel32	.LLST218
	.secrel32	.LVUS218
	.uleb128 0x3
	.long	0x3171
	.secrel32	.LLST219
	.secrel32	.LVUS219
	.uleb128 0x10
	.long	0x31b7
	.quad	.LBI565
	.word	.LVU1135
	.secrel32	.LLRL220
	.byte	0x7f
	.byte	0x48
	.uleb128 0x3
	.long	0x31cc
	.secrel32	.LLST221
	.secrel32	.LVUS221
	.uleb128 0xa
	.long	0x31d6
	.uleb128 0x3
	.long	0x31e0
	.secrel32	.LLST222
	.secrel32	.LVUS222
	.uleb128 0x1c
	.long	0x31b7
	.quad	.LBI567
	.word	.LVU1259
	.quad	.LBB567
	.quad	.LBE567-.LBB567
	.byte	0x7b
	.byte	0xd
	.uleb128 0xa
	.long	0x31d6
	.uleb128 0x3
	.long	0x31e0
	.secrel32	.LLST223
	.secrel32	.LVUS223
	.uleb128 0x3
	.long	0x31cc
	.secrel32	.LLST224
	.secrel32	.LVUS224
	.uleb128 0x1c
	.long	0x380f
	.quad	.LBI569
	.word	.LVU1261
	.quad	.LBB569
	.quad	.LBE569-.LBB569
	.byte	0x7c
	.byte	0x35
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST225
	.secrel32	.LVUS225
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST226
	.secrel32	.LVUS226
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x18
	.long	0x3273
	.quad	.LBI574
	.word	.LVU1177
	.quad	.LBB574
	.quad	.LBE574-.LBB574
	.byte	0x2
	.byte	0xbf
	.byte	0xb
	.long	0x1870
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST227
	.secrel32	.LVUS227
	.uleb128 0x3
	.long	0x3291
	.secrel32	.LLST228
	.secrel32	.LVUS228
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST229
	.secrel32	.LVUS229
	.uleb128 0x5
	.long	0x32a5
	.secrel32	.LLST230
	.secrel32	.LVUS230
	.byte	0
	.uleb128 0x24
	.long	0x2e8a
	.secrel32	.LLRL231
	.long	0x18e0
	.uleb128 0x5
	.long	0x2e8b
	.secrel32	.LLST232
	.secrel32	.LVUS232
	.uleb128 0x18
	.long	0x32b2
	.quad	.LBI578
	.word	.LVU1390
	.quad	.LBB578
	.quad	.LBE578-.LBB578
	.byte	0x2
	.byte	0xd3
	.byte	0x5c
	.long	0x18cb
	.uleb128 0x3
	.long	0x32cc
	.secrel32	.LLST233
	.secrel32	.LVUS233
	.uleb128 0x5
	.long	0x32d9
	.secrel32	.LLST234
	.secrel32	.LVUS234
	.byte	0
	.uleb128 0xe
	.quad	.LVL392
	.long	0x37b7
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0xc
	.long	0x3533
	.quad	.LBI581
	.word	.LVU1432
	.secrel32	.LLRL235
	.byte	0x2
	.byte	0xd6
	.byte	0x5
	.long	0x191b
	.uleb128 0x3
	.long	0x3548
	.secrel32	.LLST236
	.secrel32	.LVUS236
	.uleb128 0x11
	.secrel32	.LLRL235
	.uleb128 0x5
	.long	0x3555
	.secrel32	.LLST237
	.secrel32	.LVUS237
	.byte	0
	.byte	0
	.uleb128 0x18
	.long	0x350e
	.quad	.LBI587
	.word	.LVU1486
	.quad	.LBB587
	.quad	.LBE587-.LBB587
	.byte	0x2
	.byte	0xe2
	.byte	0x5
	.long	0x194f
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST238
	.secrel32	.LVUS238
	.byte	0
	.uleb128 0xc
	.long	0x350e
	.quad	.LBI589
	.word	.LVU1584
	.secrel32	.LLRL239
	.byte	0x2
	.byte	0xf8
	.byte	0x5
	.long	0x1977
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST240
	.secrel32	.LVUS240
	.byte	0
	.uleb128 0x16
	.long	0x31ef
	.quad	.LBI593
	.word	.LVU1647
	.secrel32	.LLRL241
	.word	0x10d
	.byte	0xb
	.long	0x19c6
	.uleb128 0x3
	.long	0x3217
	.secrel32	.LLST242
	.secrel32	.LVUS242
	.uleb128 0x3
	.long	0x3221
	.secrel32	.LLST243
	.secrel32	.LVUS243
	.uleb128 0x3
	.long	0x3203
	.secrel32	.LLST244
	.secrel32	.LVUS244
	.uleb128 0x3
	.long	0x320d
	.secrel32	.LLST245
	.secrel32	.LVUS245
	.byte	0
	.uleb128 0x16
	.long	0x350e
	.quad	.LBI597
	.word	.LVU1678
	.secrel32	.LLRL246
	.word	0x12d
	.byte	0x5
	.long	0x19ee
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST247
	.secrel32	.LVUS247
	.byte	0
	.uleb128 0x16
	.long	0x3141
	.quad	.LBI601
	.word	.LVU1711
	.secrel32	.LLRL248
	.word	0x137
	.byte	0x5
	.long	0x1ad7
	.uleb128 0x3
	.long	0x3159
	.secrel32	.LLST249
	.secrel32	.LVUS249
	.uleb128 0x3
	.long	0x314f
	.secrel32	.LLST250
	.secrel32	.LVUS250
	.uleb128 0xa
	.long	0x3163
	.uleb128 0x3
	.long	0x3171
	.secrel32	.LLST251
	.secrel32	.LVUS251
	.uleb128 0x10
	.long	0x31b7
	.quad	.LBI603
	.word	.LVU1713
	.secrel32	.LLRL252
	.byte	0x7f
	.byte	0x48
	.uleb128 0x3
	.long	0x31cc
	.secrel32	.LLST253
	.secrel32	.LVUS253
	.uleb128 0xa
	.long	0x31d6
	.uleb128 0xa
	.long	0x31e0
	.uleb128 0x1c
	.long	0x31b7
	.quad	.LBI605
	.word	.LVU1904
	.quad	.LBB605
	.quad	.LBE605-.LBB605
	.byte	0x7b
	.byte	0xd
	.uleb128 0xa
	.long	0x31d6
	.uleb128 0xa
	.long	0x31e0
	.uleb128 0x3
	.long	0x31cc
	.secrel32	.LLST254
	.secrel32	.LVUS254
	.uleb128 0x1c
	.long	0x380f
	.quad	.LBI607
	.word	.LVU1906
	.quad	.LBB607
	.quad	.LBE607-.LBB607
	.byte	0x7c
	.byte	0x35
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST255
	.secrel32	.LVUS255
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST256
	.secrel32	.LVUS256
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x49
	.long	0x3273
	.quad	.LBI612
	.word	.LVU1751
	.quad	.LBB612
	.quad	.LBE612-.LBB612
	.byte	0x2
	.word	0x144
	.byte	0xb
	.long	0x1ba3
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST257
	.secrel32	.LVUS257
	.uleb128 0x3
	.long	0x3291
	.secrel32	.LLST258
	.secrel32	.LVUS258
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST259
	.secrel32	.LVUS259
	.uleb128 0x5
	.long	0x32a5
	.secrel32	.LLST260
	.secrel32	.LVUS260
	.uleb128 0x10
	.long	0x3273
	.quad	.LBI614
	.word	.LVU1762
	.secrel32	.LLRL261
	.byte	0x6d
	.byte	0x10
	.uleb128 0xa
	.long	0x3291
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST262
	.secrel32	.LVUS262
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST263
	.secrel32	.LVUS263
	.uleb128 0x11
	.secrel32	.LLRL264
	.uleb128 0x29
	.long	0x32a5
	.uleb128 0x10
	.long	0x380f
	.quad	.LBI616
	.word	.LVU1764
	.secrel32	.LLRL264
	.byte	0x6e
	.byte	0x38
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST265
	.secrel32	.LVUS265
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST266
	.secrel32	.LVUS266
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x16
	.long	0x3273
	.quad	.LBI625
	.word	.LVU1812
	.secrel32	.LLRL267
	.word	0x159
	.byte	0xb
	.long	0x1bf0
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST268
	.secrel32	.LVUS268
	.uleb128 0xa
	.long	0x3291
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST269
	.secrel32	.LVUS269
	.uleb128 0x11
	.secrel32	.LLRL267
	.uleb128 0x5
	.long	0x32a5
	.secrel32	.LLST270
	.secrel32	.LVUS270
	.byte	0
	.byte	0
	.uleb128 0x16
	.long	0x350e
	.quad	.LBI630
	.word	.LVU2082
	.secrel32	.LLRL271
	.word	0x16e
	.byte	0x5
	.long	0x1c18
	.uleb128 0x3
	.long	0x3525
	.secrel32	.LLST272
	.secrel32	.LVUS272
	.byte	0
	.uleb128 0x16
	.long	0x3273
	.quad	.LBI634
	.word	.LVU2125
	.secrel32	.LLRL273
	.word	0x17a
	.byte	0xb
	.long	0x1cdd
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST274
	.secrel32	.LVUS274
	.uleb128 0x3
	.long	0x3291
	.secrel32	.LLST275
	.secrel32	.LVUS275
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST276
	.secrel32	.LVUS276
	.uleb128 0x11
	.secrel32	.LLRL273
	.uleb128 0x5
	.long	0x32a5
	.secrel32	.LLST277
	.secrel32	.LVUS277
	.uleb128 0x10
	.long	0x3273
	.quad	.LBI636
	.word	.LVU2136
	.secrel32	.LLRL278
	.byte	0x6d
	.byte	0x10
	.uleb128 0xa
	.long	0x3291
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST279
	.secrel32	.LVUS279
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST280
	.secrel32	.LVUS280
	.uleb128 0x11
	.secrel32	.LLRL281
	.uleb128 0x29
	.long	0x32a5
	.uleb128 0x10
	.long	0x380f
	.quad	.LBI638
	.word	.LVU2138
	.secrel32	.LLRL281
	.byte	0x6e
	.byte	0x38
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST282
	.secrel32	.LVUS282
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST283
	.secrel32	.LVUS283
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x16
	.long	0x3273
	.quad	.LBI649
	.word	.LVU2185
	.secrel32	.LLRL284
	.word	0x187
	.byte	0xb
	.long	0x1d2a
	.uleb128 0x3
	.long	0x3287
	.secrel32	.LLST285
	.secrel32	.LVUS285
	.uleb128 0xa
	.long	0x3291
	.uleb128 0x3
	.long	0x329b
	.secrel32	.LLST286
	.secrel32	.LVUS286
	.uleb128 0x11
	.secrel32	.LLRL284
	.uleb128 0x5
	.long	0x32a5
	.secrel32	.LLST287
	.secrel32	.LVUS287
	.byte	0
	.byte	0
	.uleb128 0x2
	.quad	.LVL156
	.long	0x36b3
	.long	0x1d4d
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7f
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x1
	.byte	0x3e
	.byte	0
	.uleb128 0x2
	.quad	.LVL180
	.long	0x37b7
	.long	0x1d65
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL189
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL195
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL197
	.long	0x32e4
	.long	0x1da6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0xc
	.long	0x186a0
	.byte	0
	.uleb128 0x2
	.quad	.LVL198
	.long	0x3565
	.long	0x1dca
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x76
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL203
	.long	0x37b7
	.long	0x1de2
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL210
	.long	0x3565
	.long	0x1e0c
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183176
	.byte	0x6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL211
	.long	0x37b7
	.long	0x1e24
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL213
	.long	0x3565
	.long	0x1e45
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7e
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL214
	.long	0x37b7
	.long	0x1e5d
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL222
	.long	0x3565
	.long	0x1e84
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL223
	.long	0x3793
	.long	0x1ea2
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7e
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL233
	.long	0x37b7
	.long	0x1eba
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL237
	.long	0x3565
	.long	0x1ee1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x87
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL238
	.long	0x37b7
	.long	0x1ef9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL239
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL241
	.long	0x3565
	.long	0x1f27
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7d
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL242
	.long	0x37b7
	.long	0x1f3f
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL244
	.long	0x3793
	.long	0x1f57
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7d
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL245
	.long	0x37b7
	.long	0x1f6f
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL248
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL252
	.long	0x37b7
	.long	0x1f94
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL254
	.long	0x37b7
	.long	0x1fac
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL255
	.long	0x37b7
	.long	0x1fc4
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL256
	.long	0x37b7
	.long	0x1fdc
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL259
	.long	0x3565
	.long	0x2003
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x73
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL260
	.long	0x37b7
	.long	0x201b
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL262
	.long	0x37b7
	.long	0x2033
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL263
	.long	0x3914
	.long	0x2057
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x71
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL265
	.long	0x3793
	.long	0x2075
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x73
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL266
	.long	0x37b7
	.long	0x208d
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL268
	.long	0x37b7
	.long	0x20a5
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL277
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL279
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL284
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL286
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL290
	.long	0x3565
	.long	0x20fa
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7c
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL291
	.long	0x37b7
	.long	0x2112
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL293
	.long	0x37b7
	.long	0x212a
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL295
	.long	0x37b7
	.long	0x2142
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL300
	.long	0x3793
	.long	0x2160
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x7c
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL301
	.long	0x37b7
	.long	0x2178
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL302
	.long	0x37b7
	.long	0x2190
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL303
	.long	0x37b7
	.long	0x21a8
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL305
	.long	0x37b7
	.long	0x21c0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL307
	.long	0x37b7
	.long	0x21d8
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL310
	.long	0x37b7
	.long	0x21f0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL312
	.long	0x37b7
	.long	0x2208
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL384
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL385
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL386
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL388
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL389
	.long	0x32e4
	.long	0x2266
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0xc
	.long	0x186a0
	.byte	0
	.uleb128 0x2
	.quad	.LVL390
	.long	0x3565
	.long	0x228f
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183008
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL398
	.long	0x37b7
	.long	0x22a7
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL411
	.long	0x3565
	.long	0x22ce
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x89
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL412
	.long	0x37b7
	.long	0x22e6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL413
	.long	0x37b7
	.long	0x22fe
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL414
	.long	0x37b7
	.long	0x2316
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL415
	.long	0x37b7
	.long	0x232e
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL417
	.long	0x3565
	.long	0x2358
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183208
	.byte	0x6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL418
	.long	0x37b7
	.long	0x2370
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL420
	.long	0x3793
	.long	0x238b
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183208
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL421
	.long	0x37b7
	.long	0x23a3
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL422
	.long	0x37b7
	.long	0x23bb
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL429
	.long	0x37b7
	.long	0x23d3
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL431
	.long	0x37b7
	.long	0x23eb
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL432
	.long	0x37b7
	.long	0x2403
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL433
	.long	0x37b7
	.long	0x241b
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL436
	.long	0x3565
	.long	0x2444
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182976
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL437
	.long	0x37b7
	.long	0x245c
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL439
	.long	0x37b7
	.long	0x2474
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL440
	.long	0x3914
	.long	0x2498
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x71
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x2
	.byte	0x78
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL442
	.long	0x3793
	.long	0x24b8
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182976
	.byte	0
	.uleb128 0x2
	.quad	.LVL443
	.long	0x37b7
	.long	0x24d0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL445
	.long	0x37b7
	.long	0x24e8
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL447
	.long	0x37b7
	.long	0x2500
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL449
	.long	0x37b7
	.long	0x2518
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL452
	.long	0x37b7
	.long	0x2530
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL453
	.long	0x37b7
	.long	0x2548
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL455
	.long	0x37b7
	.long	0x2560
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL456
	.long	0x37b7
	.long	0x2578
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL460
	.long	0x3565
	.long	0x25a1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182960
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL461
	.long	0x37b7
	.long	0x25b9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL463
	.long	0x37b7
	.long	0x25d1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL465
	.long	0x37b7
	.long	0x25e9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL470
	.long	0x3793
	.long	0x2609
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182960
	.byte	0
	.uleb128 0x2
	.quad	.LVL471
	.long	0x37b7
	.long	0x2621
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL472
	.long	0x37b7
	.long	0x2639
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL474
	.long	0x37b7
	.long	0x2651
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL476
	.long	0x37b7
	.long	0x2669
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL484
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL486
	.long	0x37b7
	.long	0x268e
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL487
	.long	0x37b7
	.long	0x26a6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL488
	.long	0x37b7
	.long	0x26be
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL490
	.long	0x37b7
	.long	0x26d6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL492
	.long	0x37b7
	.long	0x26ee
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL495
	.long	0x37b7
	.long	0x2706
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL497
	.long	0x37b7
	.long	0x271e
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL581
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL582
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL583
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL584
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL585
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL587
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL588
	.long	0x37b7
	.uleb128 0x2
	.quad	.LVL590
	.long	0x37b7
	.long	0x2791
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL592
	.long	0x37b7
	.long	0x27a9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL594
	.long	0x37b7
	.long	0x27c1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL595
	.long	0x37b7
	.long	0x27d9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL597
	.long	0x37b7
	.long	0x27f1
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL600
	.long	0x3565
	.long	0x281a
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182944
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183168
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL601
	.long	0x37b7
	.long	0x2832
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL603
	.long	0x37b7
	.long	0x284a
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL604
	.long	0x3914
	.long	0x286e
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x71
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x2
	.byte	0x78
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL605
	.long	0x3793
	.long	0x288e
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182944
	.byte	0
	.uleb128 0x2
	.quad	.LVL606
	.long	0x37b7
	.long	0x28a6
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.uleb128 0x7
	.quad	.LVL615
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL616
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL618
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL620
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL623
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL625
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL648
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL649
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL651
	.long	0x37b7
	.uleb128 0x7
	.quad	.LVL654
	.long	0x2fa2
	.uleb128 0x2
	.quad	.LVL655
	.long	0x37b7
	.long	0x2940
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL656
	.long	0x37b7
	.long	0x2958
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL658
	.long	0x37b7
	.long	0x2970
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL662
	.long	0x2fa2
	.long	0x298b
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0
	.uleb128 0x2
	.quad	.LVL663
	.long	0x37b7
	.long	0x29a3
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL664
	.long	0x37b7
	.long	0x29bb
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x72
	.sleb128 0
	.byte	0
	.uleb128 0x2
	.quad	.LVL665
	.long	0x36b3
	.long	0x29e0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x4
	.byte	0x91
	.sleb128 -182880
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x1
	.byte	0x33
	.byte	0
	.uleb128 0xe
	.quad	.LVL666
	.long	0x37b7
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x7
	.quad	.LVL85
	.long	0x3b33
	.uleb128 0x2
	.quad	.LVL103
	.long	0x7e5
	.long	0x2a1a
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x1
	.byte	0x30
	.byte	0
	.uleb128 0x7
	.quad	.LVL104
	.long	0x3832
	.uleb128 0x7
	.quad	.LVL108
	.long	0x3832
	.byte	0
	.uleb128 0x13
	.ascii "fn0\0"
	.byte	0x2
	.byte	0x4
	.byte	0xd
	.long	0x374
	.long	0x2e97
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x2
	.byte	0x4
	.byte	0x1a
	.long	0x2e97
	.uleb128 0x6
	.ascii "depth\0"
	.byte	0x2
	.byte	0x4
	.byte	0x24
	.long	0xb8
	.uleb128 0x6
	.ascii "site_start\0"
	.byte	0x2
	.byte	0x4
	.byte	0x32
	.long	0xb8
	.uleb128 0x6
	.ascii "site_end\0"
	.byte	0x2
	.byte	0x4
	.byte	0x45
	.long	0xb8
	.uleb128 0x6
	.ascii "result\0"
	.byte	0x2
	.byte	0x4
	.byte	0x58
	.long	0x2e9c
	.uleb128 0x4
	.ascii "r0\0"
	.byte	0x2
	.byte	0x5
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r1\0"
	.byte	0x2
	.byte	0x6
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r2\0"
	.byte	0x2
	.byte	0x7
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r3\0"
	.byte	0x2
	.byte	0x8
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r4\0"
	.byte	0x2
	.byte	0x9
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r5\0"
	.byte	0x2
	.byte	0xa
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r6\0"
	.byte	0x2
	.byte	0xb
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r7\0"
	.byte	0x2
	.byte	0xc
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r8\0"
	.byte	0x2
	.byte	0xd
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r9\0"
	.byte	0x2
	.byte	0xe
	.byte	0xa
	.long	0x374
	.uleb128 0x4
	.ascii "r10\0"
	.byte	0x2
	.byte	0xf
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r11\0"
	.byte	0x2
	.byte	0x10
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r12\0"
	.byte	0x2
	.byte	0x11
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r13\0"
	.byte	0x2
	.byte	0x12
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r14\0"
	.byte	0x2
	.byte	0x13
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r15\0"
	.byte	0x2
	.byte	0x14
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r16\0"
	.byte	0x2
	.byte	0x15
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r17\0"
	.byte	0x2
	.byte	0x16
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r18\0"
	.byte	0x2
	.byte	0x17
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r19\0"
	.byte	0x2
	.byte	0x18
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r20\0"
	.byte	0x2
	.byte	0x19
	.byte	0xd
	.long	0x149
	.uleb128 0x4
	.ascii "r21\0"
	.byte	0x2
	.byte	0x1a
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r22\0"
	.byte	0x2
	.byte	0x1b
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r23\0"
	.byte	0x2
	.byte	0x1c
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r24\0"
	.byte	0x2
	.byte	0x1d
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r25\0"
	.byte	0x2
	.byte	0x1e
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r26\0"
	.byte	0x2
	.byte	0x1f
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r27\0"
	.byte	0x2
	.byte	0x20
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r28\0"
	.byte	0x2
	.byte	0x21
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r29\0"
	.byte	0x2
	.byte	0x22
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r30\0"
	.byte	0x2
	.byte	0x23
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r31\0"
	.byte	0x2
	.byte	0x24
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r32\0"
	.byte	0x2
	.byte	0x25
	.byte	0xa
	.long	0x374
	.uleb128 0x4
	.ascii "r33\0"
	.byte	0x2
	.byte	0x26
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r34\0"
	.byte	0x2
	.byte	0x27
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r35\0"
	.byte	0x2
	.byte	0x28
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r36\0"
	.byte	0x2
	.byte	0x29
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r37\0"
	.byte	0x2
	.byte	0x2a
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r38\0"
	.byte	0x2
	.byte	0x2b
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r39\0"
	.byte	0x2
	.byte	0x2c
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r40\0"
	.byte	0x2
	.byte	0x2d
	.byte	0xa
	.long	0x374
	.uleb128 0x4
	.ascii "r41\0"
	.byte	0x2
	.byte	0x2e
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r42\0"
	.byte	0x2
	.byte	0x2f
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r43\0"
	.byte	0x2
	.byte	0x30
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r44\0"
	.byte	0x2
	.byte	0x31
	.byte	0xd
	.long	0x149
	.uleb128 0x4
	.ascii "r45\0"
	.byte	0x2
	.byte	0x32
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r46\0"
	.byte	0x2
	.byte	0x33
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r47\0"
	.byte	0x2
	.byte	0x34
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r48\0"
	.byte	0x2
	.byte	0x35
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r49\0"
	.byte	0x2
	.byte	0x36
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r50\0"
	.byte	0x2
	.byte	0x37
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r51\0"
	.byte	0x2
	.byte	0x38
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r52\0"
	.byte	0x2
	.byte	0x39
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r53\0"
	.byte	0x2
	.byte	0x3a
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r54\0"
	.byte	0x2
	.byte	0x3b
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r55\0"
	.byte	0x2
	.byte	0x3c
	.byte	0xa
	.long	0x374
	.uleb128 0x4
	.ascii "r56\0"
	.byte	0x2
	.byte	0x3d
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r57\0"
	.byte	0x2
	.byte	0x3e
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "r58\0"
	.byte	0x2
	.byte	0x3f
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r59\0"
	.byte	0x2
	.byte	0x40
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r60\0"
	.byte	0x2
	.byte	0x41
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r61\0"
	.byte	0x2
	.byte	0x42
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r62\0"
	.byte	0x2
	.byte	0x43
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r63\0"
	.byte	0x2
	.byte	0x44
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r64\0"
	.byte	0x2
	.byte	0x45
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r65\0"
	.byte	0x2
	.byte	0x46
	.byte	0xd
	.long	0x149
	.uleb128 0x4
	.ascii "r66\0"
	.byte	0x2
	.byte	0x47
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "r67\0"
	.byte	0x2
	.byte	0x48
	.byte	0xd
	.long	0x149
	.uleb128 0x4
	.ascii "s0\0"
	.byte	0x2
	.byte	0x49
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "s1\0"
	.byte	0x2
	.byte	0x4a
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "s2\0"
	.byte	0x2
	.byte	0x4b
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "s3\0"
	.byte	0x2
	.byte	0x4c
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "s4\0"
	.byte	0x2
	.byte	0x4d
	.byte	0x9
	.long	0x37d
	.uleb128 0x4
	.ascii "s5\0"
	.byte	0x2
	.byte	0x4e
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "s6\0"
	.byte	0x2
	.byte	0x4f
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "s7\0"
	.byte	0x2
	.byte	0x50
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "s8\0"
	.byte	0x2
	.byte	0x51
	.byte	0xd
	.long	0x177
	.uleb128 0x4
	.ascii "s9\0"
	.byte	0x2
	.byte	0x52
	.byte	0xd
	.long	0x177
	.uleb128 0x19
	.ascii "cleanup\0"
	.word	0x1a9
	.uleb128 0x1d
	.ascii "b0\0"
	.byte	0x55
	.uleb128 0x1d
	.ascii "b1\0"
	.byte	0x7f
	.uleb128 0x1d
	.ascii "b2\0"
	.byte	0x88
	.uleb128 0x1d
	.ascii "b3\0"
	.byte	0xc6
	.uleb128 0x1d
	.ascii "b4\0"
	.byte	0xed
	.uleb128 0x1d
	.ascii "b5\0"
	.byte	0xf6
	.uleb128 0x19
	.ascii "b6\0"
	.word	0x117
	.uleb128 0x19
	.ascii "b7\0"
	.word	0x12b
	.uleb128 0x19
	.ascii "b8\0"
	.word	0x14b
	.uleb128 0x19
	.ascii "b10\0"
	.word	0x160
	.uleb128 0x19
	.ascii "b9\0"
	.word	0x14e
	.uleb128 0x19
	.ascii "b11\0"
	.word	0x169
	.uleb128 0x19
	.ascii "b12\0"
	.word	0x18e
	.uleb128 0x2a
	.long	0x2e8a
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x2
	.byte	0x60
	.byte	0x10
	.long	0xb8
	.byte	0
	.uleb128 0x1e
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x2
	.byte	0xd3
	.byte	0x10
	.long	0xb8
	.byte	0
	.byte	0
	.uleb128 0x15
	.long	0x605
	.uleb128 0x15
	.long	0x149
	.uleb128 0x1f
	.ascii "emit_result\0"
	.byte	0xac
	.long	0x2f22
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0xac
	.byte	0x22
	.long	0x2e97
	.uleb128 0x6
	.ascii "elapsed\0"
	.byte	0x1
	.byte	0xac
	.byte	0x2b
	.long	0x1ce
	.uleb128 0x4
	.ascii "comma\0"
	.byte	0x1
	.byte	0xad
	.byte	0x23
	.long	0x374
	.uleb128 0x2a
	.long	0x2ef9
	.uleb128 0x4
	.ascii "start\0"
	.byte	0x1
	.byte	0xae
	.byte	0x10
	.long	0xb8
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x1
	.byte	0xae
	.byte	0x18
	.long	0xb8
	.byte	0
	.uleb128 0x2a
	.long	0x2f09
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x1
	.byte	0xb5
	.byte	0x14
	.long	0xb8
	.byte	0
	.uleb128 0x1e
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x1
	.byte	0xba
	.byte	0x10
	.long	0xb8
	.uleb128 0x1e
	.uleb128 0x4
	.ascii "e\0"
	.byte	0x1
	.byte	0xbb
	.byte	0x17
	.long	0x3f0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x13
	.ascii "options\0"
	.byte	0x1
	.byte	0x9d
	.byte	0xd
	.long	0x374
	.long	0x2f7f
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x9d
	.byte	0x1e
	.long	0x2e97
	.uleb128 0x6
	.ascii "argc\0"
	.byte	0x1
	.byte	0x9d
	.byte	0x24
	.long	0x108
	.uleb128 0x6
	.ascii "argv\0"
	.byte	0x1
	.byte	0x9d
	.byte	0x30
	.long	0x2fc
	.uleb128 0x1e
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x1
	.byte	0x9e
	.byte	0xd
	.long	0x108
	.uleb128 0x1e
	.uleb128 0x4
	.ascii "end\0"
	.byte	0x1
	.byte	0xa0
	.byte	0xf
	.long	0x200
	.uleb128 0x4
	.ascii "n\0"
	.byte	0x1
	.byte	0xa0
	.byte	0x2c
	.long	0xc7
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x13
	.ascii "new_context\0"
	.byte	0x1
	.byte	0x9a
	.byte	0x10
	.long	0x605
	.long	0x2fa2
	.uleb128 0x4
	.ascii "c\0"
	.byte	0x1
	.byte	0x9b
	.byte	0xd
	.long	0x605
	.byte	0
	.uleb128 0x2b
	.ascii "print_i64\0"
	.byte	0x98
	.quad	.LFB7026
	.quad	.LFE7026-.LFB7026
	.uleb128 0x1
	.byte	0x9c
	.long	0x30b5
	.uleb128 0x17
	.ascii "c\0"
	.byte	0x98
	.byte	0x20
	.long	0x2e97
	.secrel32	.LLST0
	.secrel32	.LVUS0
	.uleb128 0x17
	.ascii "n\0"
	.byte	0x98
	.byte	0x2a
	.long	0x177
	.secrel32	.LLST1
	.secrel32	.LVUS1
	.uleb128 0x25
	.ascii "line\0"
	.byte	0x98
	.byte	0x34
	.long	0x30b5
	.uleb128 0x2
	.byte	0x91
	.sleb128 -64
	.uleb128 0xc
	.long	0x30c5
	.quad	.LBI125
	.word	.LVU9
	.secrel32	.LLRL2
	.byte	0x1
	.byte	0x98
	.byte	0x68
	.long	0x3086
	.uleb128 0x3
	.long	0x30d7
	.secrel32	.LLST3
	.secrel32	.LVUS3
	.uleb128 0x3
	.long	0x30e1
	.secrel32	.LLST4
	.secrel32	.LVUS4
	.uleb128 0x11
	.secrel32	.LLRL2
	.uleb128 0x5
	.long	0x30ee
	.secrel32	.LLST5
	.secrel32	.LVUS5
	.uleb128 0xc
	.long	0x380f
	.quad	.LBI127
	.word	.LVU19
	.secrel32	.LLRL6
	.byte	0x1
	.byte	0x95
	.byte	0x2c
	.long	0x3070
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST7
	.secrel32	.LVUS7
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST8
	.secrel32	.LVUS8
	.byte	0
	.uleb128 0xe
	.quad	.LVL4
	.long	0x714
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0xe
	.quad	.LVL3
	.long	0x72d
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x2
	.byte	0x8
	.byte	0x20
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x9
	.byte	0x3
	.quad	.LC0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x59
	.uleb128 0x3
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0
	.byte	0
	.uleb128 0x23
	.long	0xab
	.long	0x30c5
	.uleb128 0x31
	.long	0xc7
	.byte	0x1f
	.byte	0
	.uleb128 0x1f
	.ascii "append_line\0"
	.byte	0x93
	.long	0x30f9
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x93
	.byte	0x22
	.long	0x2e97
	.uleb128 0x6
	.ascii "line\0"
	.byte	0x1
	.byte	0x93
	.byte	0x30
	.long	0x1e1
	.uleb128 0x4
	.ascii "n\0"
	.byte	0x1
	.byte	0x94
	.byte	0xc
	.long	0xb8
	.byte	0
	.uleb128 0x13
	.ascii "clone_ref\0"
	.byte	0x1
	.byte	0x80
	.byte	0xc
	.long	0x37d
	.long	0x3141
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x80
	.byte	0x1f
	.long	0x2e97
	.uleb128 0x6
	.ascii "original\0"
	.byte	0x1
	.byte	0x80
	.byte	0x25
	.long	0x37d
	.uleb128 0x4
	.ascii "r\0"
	.byte	0x1
	.byte	0x81
	.byte	0x9
	.long	0x37d
	.uleb128 0x1e
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x1
	.byte	0x83
	.byte	0x10
	.long	0xb8
	.byte	0
	.byte	0
	.uleb128 0x1f
	.ascii "set_i64\0"
	.byte	0x7f
	.long	0x3180
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x7f
	.byte	0x1e
	.long	0x2e97
	.uleb128 0x6
	.ascii "r\0"
	.byte	0x1
	.byte	0x7f
	.byte	0x24
	.long	0x37d
	.uleb128 0x6
	.ascii "index\0"
	.byte	0x1
	.byte	0x7f
	.byte	0x2e
	.long	0x177
	.uleb128 0x6
	.ascii "value\0"
	.byte	0x1
	.byte	0x7f
	.byte	0x3c
	.long	0x177
	.byte	0
	.uleb128 0x13
	.ascii "get_i64\0"
	.byte	0x1
	.byte	0x7e
	.byte	0x10
	.long	0x177
	.long	0x31b7
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x7e
	.byte	0x21
	.long	0x2e97
	.uleb128 0x6
	.ascii "r\0"
	.byte	0x1
	.byte	0x7e
	.byte	0x27
	.long	0x37d
	.uleb128 0x6
	.ascii "index\0"
	.byte	0x1
	.byte	0x7e
	.byte	0x31
	.long	0x177
	.byte	0
	.uleb128 0x13
	.ascii "index_ok\0"
	.byte	0x1
	.byte	0x7b
	.byte	0xd
	.long	0x374
	.long	0x31ef
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x7b
	.byte	0x1f
	.long	0x2e97
	.uleb128 0x6
	.ascii "r\0"
	.byte	0x1
	.byte	0x7b
	.byte	0x25
	.long	0x37d
	.uleb128 0x6
	.ascii "index\0"
	.byte	0x1
	.byte	0x7b
	.byte	0x2f
	.long	0x177
	.byte	0
	.uleb128 0x13
	.ascii "div_i64\0"
	.byte	0x1
	.byte	0x76
	.byte	0x10
	.long	0x177
	.long	0x3234
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x76
	.byte	0x21
	.long	0x2e97
	.uleb128 0x6
	.ascii "a\0"
	.byte	0x1
	.byte	0x76
	.byte	0x2b
	.long	0x177
	.uleb128 0x6
	.ascii "b\0"
	.byte	0x1
	.byte	0x76
	.byte	0x35
	.long	0x177
	.uleb128 0x6
	.ascii "remainder\0"
	.byte	0x1
	.byte	0x76
	.byte	0x3c
	.long	0x374
	.byte	0
	.uleb128 0x13
	.ascii "mul_i64\0"
	.byte	0x1
	.byte	0x73
	.byte	0x10
	.long	0x177
	.long	0x3273
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x73
	.byte	0x21
	.long	0x2e97
	.uleb128 0x6
	.ascii "a\0"
	.byte	0x1
	.byte	0x73
	.byte	0x2b
	.long	0x177
	.uleb128 0x6
	.ascii "b\0"
	.byte	0x1
	.byte	0x73
	.byte	0x35
	.long	0x177
	.uleb128 0x4
	.ascii "out\0"
	.byte	0x1
	.byte	0x74
	.byte	0xd
	.long	0x177
	.byte	0
	.uleb128 0x13
	.ascii "add_i64\0"
	.byte	0x1
	.byte	0x6d
	.byte	0x10
	.long	0x177
	.long	0x32b2
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x6d
	.byte	0x21
	.long	0x2e97
	.uleb128 0x6
	.ascii "a\0"
	.byte	0x1
	.byte	0x6d
	.byte	0x2b
	.long	0x177
	.uleb128 0x6
	.ascii "b\0"
	.byte	0x1
	.byte	0x6d
	.byte	0x35
	.long	0x177
	.uleb128 0x4
	.ascii "out\0"
	.byte	0x1
	.byte	0x6e
	.byte	0xd
	.long	0x177
	.byte	0
	.uleb128 0x13
	.ascii "from_i64_bits\0"
	.byte	0x1
	.byte	0x6b
	.byte	0x10
	.long	0x177
	.long	0x32e4
	.uleb128 0x6
	.ascii "bits\0"
	.byte	0x1
	.byte	0x6b
	.byte	0x27
	.long	0x187
	.uleb128 0x4
	.ascii "n\0"
	.byte	0x1
	.byte	0x6b
	.byte	0x37
	.long	0x177
	.byte	0
	.uleb128 0x38
	.ascii "allocate_ref\0"
	.byte	0x5c
	.byte	0xc
	.long	0x37d
	.quad	.LFB7013
	.quad	.LFE7013-.LFB7013
	.uleb128 0x1
	.byte	0x9c
	.long	0x350e
	.uleb128 0x17
	.ascii "c\0"
	.byte	0x5c
	.byte	0x22
	.long	0x2e97
	.secrel32	.LLST9
	.secrel32	.LVUS9
	.uleb128 0x17
	.ascii "n\0"
	.byte	0x5c
	.byte	0x2e
	.long	0x187
	.secrel32	.LLST10
	.secrel32	.LVUS10
	.uleb128 0x21
	.ascii "none\0"
	.byte	0x5e
	.byte	0x9
	.long	0x37d
	.secrel32	.LLST11
	.secrel32	.LVUS11
	.uleb128 0x21
	.ascii "b\0"
	.byte	0x61
	.byte	0xd
	.long	0x36f
	.secrel32	.LLST12
	.secrel32	.LVUS12
	.uleb128 0x21
	.ascii "r\0"
	.byte	0x69
	.byte	0x9
	.long	0x37d
	.secrel32	.LLST13
	.secrel32	.LVUS13
	.uleb128 0x18
	.long	0x37d3
	.quad	.LBI148
	.word	.LVU99
	.quad	.LBB148
	.quad	.LBE148-.LBB148
	.byte	0x1
	.byte	0x68
	.byte	0x5
	.long	0x3417
	.uleb128 0x3
	.long	0x37df
	.secrel32	.LLST14
	.secrel32	.LVUS14
	.uleb128 0x3
	.long	0x37e9
	.secrel32	.LLST15
	.secrel32	.LVUS15
	.uleb128 0x3
	.long	0x37f5
	.secrel32	.LLST16
	.secrel32	.LVUS16
	.uleb128 0x3
	.long	0x3800
	.secrel32	.LLST17
	.secrel32	.LVUS17
	.uleb128 0x1c
	.long	0x37d3
	.quad	.LBI150
	.word	.LVU102
	.quad	.LBB150
	.quad	.LBE150-.LBB150
	.byte	0x39
	.byte	0xd
	.uleb128 0x3
	.long	0x37df
	.secrel32	.LLST18
	.secrel32	.LVUS18
	.uleb128 0x3
	.long	0x37e9
	.secrel32	.LLST19
	.secrel32	.LVUS19
	.uleb128 0x3
	.long	0x37f5
	.secrel32	.LLST20
	.secrel32	.LVUS20
	.uleb128 0x3
	.long	0x3800
	.secrel32	.LLST21
	.secrel32	.LVUS21
	.byte	0
	.byte	0
	.uleb128 0xc
	.long	0x380f
	.quad	.LBI153
	.word	.LVU116
	.secrel32	.LLRL22
	.byte	0x1
	.byte	0x5f
	.byte	0x37
	.long	0x344c
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST23
	.secrel32	.LVUS23
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST24
	.secrel32	.LVUS24
	.byte	0
	.uleb128 0x18
	.long	0x380f
	.quad	.LBI157
	.word	.LVU136
	.quad	.LBB157
	.quad	.LBE157-.LBB157
	.byte	0x1
	.byte	0x64
	.byte	0x23
	.long	0x348d
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST25
	.secrel32	.LVUS25
	.uleb128 0x3
	.long	0x3824
	.secrel32	.LLST26
	.secrel32	.LVUS26
	.byte	0
	.uleb128 0xc
	.long	0x380f
	.quad	.LBI159
	.word	.LVU144
	.secrel32	.LLRL27
	.byte	0x1
	.byte	0x60
	.byte	0x2c
	.long	0x34c5
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST28
	.secrel32	.LVUS28
	.uleb128 0x20
	.long	0x3824
	.uleb128 0xa
	.byte	0x3
	.quad	.LC4
	.byte	0x9f
	.byte	0
	.uleb128 0x2
	.quad	.LVL20
	.long	0x787
	.long	0x34dc
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x1
	.byte	0x48
	.byte	0
	.uleb128 0x2
	.quad	.LVL35
	.long	0x768
	.long	0x34f9
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x74
	.sleb128 0
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x51
	.uleb128 0x1
	.byte	0x38
	.byte	0
	.uleb128 0xe
	.quad	.LVL36
	.long	0x754
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0x13
	.ascii "borrow_ref\0"
	.byte	0x1
	.byte	0x5b
	.byte	0xc
	.long	0x37d
	.long	0x3533
	.uleb128 0x6
	.ascii "from\0"
	.byte	0x1
	.byte	0x5b
	.byte	0x1b
	.long	0x37d
	.byte	0
	.uleb128 0x13
	.ascii "move_ref\0"
	.byte	0x1
	.byte	0x5a
	.byte	0xc
	.long	0x37d
	.long	0x3560
	.uleb128 0x6
	.ascii "from\0"
	.byte	0x1
	.byte	0x5a
	.byte	0x1a
	.long	0x3560
	.uleb128 0x4
	.ascii "r\0"
	.byte	0x1
	.byte	0x5a
	.byte	0x3a
	.long	0x37d
	.byte	0
	.uleb128 0x15
	.long	0x37d
	.uleb128 0x2b
	.ascii "put_ref\0"
	.byte	0x55
	.quad	.LFB7010
	.quad	.LFE7010-.LFB7010
	.uleb128 0x1
	.byte	0x9c
	.long	0x36b3
	.uleb128 0x17
	.ascii "c\0"
	.byte	0x55
	.byte	0x1e
	.long	0x2e97
	.secrel32	.LLST60
	.secrel32	.LVUS60
	.uleb128 0x17
	.ascii "to\0"
	.byte	0x55
	.byte	0x26
	.long	0x3560
	.secrel32	.LLST61
	.secrel32	.LVUS61
	.uleb128 0x17
	.ascii "value\0"
	.byte	0x55
	.byte	0x2e
	.long	0x37d
	.secrel32	.LLST62
	.secrel32	.LVUS62
	.uleb128 0xc
	.long	0x3793
	.quad	.LBI225
	.word	.LVU281
	.secrel32	.LLRL63
	.byte	0x1
	.byte	0x57
	.byte	0x14
	.long	0x36a5
	.uleb128 0x3
	.long	0x37a2
	.secrel32	.LLST64
	.secrel32	.LVUS64
	.uleb128 0x3
	.long	0x37ac
	.secrel32	.LLST65
	.secrel32	.LVUS65
	.uleb128 0xc
	.long	0x37d3
	.quad	.LBI227
	.word	.LVU287
	.secrel32	.LLRL66
	.byte	0x1
	.byte	0x44
	.byte	0x9
	.long	0x368a
	.uleb128 0x3
	.long	0x37df
	.secrel32	.LLST67
	.secrel32	.LVUS67
	.uleb128 0x3
	.long	0x37e9
	.secrel32	.LLST68
	.secrel32	.LVUS68
	.uleb128 0x3
	.long	0x37f5
	.secrel32	.LLST69
	.secrel32	.LVUS69
	.uleb128 0x3
	.long	0x3800
	.secrel32	.LLST68
	.secrel32	.LVUS68
	.uleb128 0x10
	.long	0x37d3
	.quad	.LBI229
	.word	.LVU290
	.secrel32	.LLRL71
	.byte	0x39
	.byte	0xd
	.uleb128 0x3
	.long	0x37df
	.secrel32	.LLST72
	.secrel32	.LVUS72
	.uleb128 0x3
	.long	0x37e9
	.secrel32	.LLST73
	.secrel32	.LVUS73
	.uleb128 0x3
	.long	0x37f5
	.secrel32	.LLST74
	.secrel32	.LVUS74
	.uleb128 0x3
	.long	0x3800
	.secrel32	.LLST73
	.secrel32	.LVUS73
	.byte	0
	.byte	0
	.uleb128 0x7
	.quad	.LVL77
	.long	0x754
	.uleb128 0x4a
	.quad	.LVL80
	.long	0x754
	.byte	0
	.uleb128 0x7
	.quad	.LVL81
	.long	0x3793
	.byte	0
	.uleb128 0x2b
	.ascii "clear_refs\0"
	.byte	0x4a
	.quad	.LFB7009
	.quad	.LFE7009-.LFB7009
	.uleb128 0x1
	.byte	0x9c
	.long	0x378e
	.uleb128 0x17
	.ascii "c\0"
	.byte	0x4a
	.byte	0x21
	.long	0x2e97
	.secrel32	.LLST54
	.secrel32	.LVUS54
	.uleb128 0x17
	.ascii "refs\0"
	.byte	0x4a
	.byte	0x2a
	.long	0x378e
	.secrel32	.LLST55
	.secrel32	.LVUS55
	.uleb128 0x17
	.ascii "n\0"
	.byte	0x4a
	.byte	0x37
	.long	0xb8
	.secrel32	.LLST56
	.secrel32	.LVUS56
	.uleb128 0x4b
	.quad	.LBB213
	.quad	.LBE213-.LBB213
	.long	0x3771
	.uleb128 0x25
	.ascii "best\0"
	.byte	0x4c
	.byte	0x10
	.long	0xb8
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x21
	.ascii "id\0"
	.byte	0x4c
	.byte	0x21
	.long	0x187
	.secrel32	.LLST57
	.secrel32	.LVUS57
	.uleb128 0x4c
	.secrel32	.LLRL58
	.long	0x375c
	.uleb128 0x21
	.ascii "i\0"
	.byte	0x4d
	.byte	0x15
	.long	0xb8
	.secrel32	.LLST59
	.secrel32	.LVUS59
	.byte	0
	.uleb128 0xe
	.quad	.LVL61
	.long	0x3793
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x75
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0x4d
	.quad	.LBB217
	.quad	.LBE217-.LBB217
	.uleb128 0x4
	.ascii "i\0"
	.byte	0x1
	.byte	0x53
	.byte	0x11
	.long	0xb8
	.byte	0
	.byte	0
	.uleb128 0x15
	.long	0x3560
	.uleb128 0x1f
	.ascii "drop_ref\0"
	.byte	0x41
	.long	0x37b7
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x41
	.byte	0x1f
	.long	0x2e97
	.uleb128 0x6
	.ascii "r\0"
	.byte	0x1
	.byte	0x41
	.byte	0x27
	.long	0x3560
	.byte	0
	.uleb128 0x13
	.ascii "tick\0"
	.byte	0x1
	.byte	0x3c
	.byte	0xd
	.long	0x374
	.long	0x37d3
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x3c
	.byte	0x1b
	.long	0x2e97
	.byte	0
	.uleb128 0x1f
	.ascii "event\0"
	.byte	0x39
	.long	0x380f
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x39
	.byte	0x1c
	.long	0x2e97
	.uleb128 0x4e
	.secrel32	.LASF3
	.byte	0x1
	.byte	0x39
	.byte	0x24
	.long	0x374
	.uleb128 0x6
	.ascii "id\0"
	.byte	0x1
	.byte	0x39
	.byte	0x39
	.long	0x187
	.uleb128 0x6
	.ascii "bytes\0"
	.byte	0x1
	.byte	0x39
	.byte	0x44
	.long	0xb8
	.byte	0
	.uleb128 0x1f
	.ascii "fail\0"
	.byte	0x35
	.long	0x3832
	.uleb128 0x6
	.ascii "c\0"
	.byte	0x1
	.byte	0x35
	.byte	0x1b
	.long	0x2e97
	.uleb128 0x6
	.ascii "code\0"
	.byte	0x1
	.byte	0x35
	.byte	0x2a
	.long	0x1e1
	.byte	0
	.uleb128 0x38
	.ascii "now_ns\0"
	.byte	0x2c
	.byte	0xf
	.long	0x1ce
	.quad	.LFB7003
	.quad	.LFE7003-.LFB7003
	.uleb128 0x1
	.byte	0x9c
	.long	0x389b
	.uleb128 0x25
	.ascii "n\0"
	.byte	0x2e
	.byte	0x13
	.long	0x2cb
	.uleb128 0x2
	.byte	0x91
	.sleb128 -32
	.uleb128 0x25
	.ascii "f\0"
	.byte	0x2e
	.byte	0x16
	.long	0x2cb
	.uleb128 0x2
	.byte	0x91
	.sleb128 -24
	.uleb128 0x2
	.quad	.LVL14
	.long	0x6c7
	.long	0x3886
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x91
	.sleb128 -32
	.byte	0
	.uleb128 0xe
	.quad	.LVL15
	.long	0x69b
	.uleb128 0x1
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x2
	.byte	0x91
	.sleb128 -24
	.byte	0
	.byte	0
	.uleb128 0x2c
	.long	0x37b7
	.quad	.LFB7007
	.quad	.LFE7007-.LFB7007
	.uleb128 0x1
	.byte	0x9c
	.long	0x3914
	.uleb128 0x20
	.long	0x37c8
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x10
	.long	0x37b7
	.quad	.LBI167
	.word	.LVU157
	.secrel32	.LLRL29
	.byte	0x3c
	.byte	0xd
	.uleb128 0x3
	.long	0x37c8
	.secrel32	.LLST30
	.secrel32	.LVUS30
	.uleb128 0x10
	.long	0x380f
	.quad	.LBI169
	.word	.LVU159
	.secrel32	.LLRL31
	.byte	0x3e
	.byte	0x24
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST32
	.secrel32	.LVUS32
	.uleb128 0x20
	.long	0x3824
	.uleb128 0xa
	.byte	0x3
	.quad	.LC6
	.byte	0x9f
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x2c
	.long	0x3180
	.quad	.LFB7038
	.quad	.LFE7038-.LFB7038
	.uleb128 0x1
	.byte	0x9c
	.long	0x39e8
	.uleb128 0x20
	.long	0x3194
	.uleb128 0x1
	.byte	0x52
	.uleb128 0x20
	.long	0x31a8
	.uleb128 0x1
	.byte	0x58
	.uleb128 0x3
	.long	0x319e
	.secrel32	.LLST33
	.secrel32	.LVUS33
	.uleb128 0x10
	.long	0x31b7
	.quad	.LBI183
	.word	.LVU170
	.secrel32	.LLRL34
	.byte	0x7e
	.byte	0x41
	.uleb128 0x3
	.long	0x31cc
	.secrel32	.LLST35
	.secrel32	.LVUS35
	.uleb128 0xa
	.long	0x31d6
	.uleb128 0x3
	.long	0x31e0
	.secrel32	.LLST36
	.secrel32	.LVUS36
	.uleb128 0x10
	.long	0x31b7
	.quad	.LBI185
	.word	.LVU177
	.secrel32	.LLRL37
	.byte	0x7b
	.byte	0xd
	.uleb128 0xa
	.long	0x31d6
	.uleb128 0x3
	.long	0x31e0
	.secrel32	.LLST38
	.secrel32	.LVUS38
	.uleb128 0x3
	.long	0x31cc
	.secrel32	.LLST39
	.secrel32	.LVUS39
	.uleb128 0x10
	.long	0x380f
	.quad	.LBI187
	.word	.LVU179
	.secrel32	.LLRL40
	.byte	0x7c
	.byte	0x35
	.uleb128 0x3
	.long	0x381a
	.secrel32	.LLST41
	.secrel32	.LVUS41
	.uleb128 0x20
	.long	0x3824
	.uleb128 0xa
	.byte	0x3
	.quad	.LC7
	.byte	0x9f
	.byte	0
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x2c
	.long	0x3793
	.quad	.LFB7008
	.quad	.LFE7008-.LFB7008
	.uleb128 0x1
	.byte	0x9c
	.long	0x3ad1
	.uleb128 0x3
	.long	0x37a2
	.secrel32	.LLST42
	.secrel32	.LVUS42
	.uleb128 0x3
	.long	0x37ac
	.secrel32	.LLST43
	.secrel32	.LVUS43
	.uleb128 0xc
	.long	0x37d3
	.quad	.LBI204
	.word	.LVU197
	.secrel32	.LLRL44
	.byte	0x1
	.byte	0x44
	.byte	0x9
	.long	0x3ab6
	.uleb128 0x3
	.long	0x37df
	.secrel32	.LLST45
	.secrel32	.LVUS45
	.uleb128 0x3
	.long	0x37e9
	.secrel32	.LLST46
	.secrel32	.LVUS46
	.uleb128 0x3
	.long	0x37f5
	.secrel32	.LLST47
	.secrel32	.LVUS47
	.uleb128 0x3
	.long	0x3800
	.secrel32	.LLST46
	.secrel32	.LVUS46
	.uleb128 0x10
	.long	0x37d3
	.quad	.LBI206
	.word	.LVU200
	.secrel32	.LLRL49
	.byte	0x39
	.byte	0xd
	.uleb128 0x3
	.long	0x37df
	.secrel32	.LLST50
	.secrel32	.LVUS50
	.uleb128 0x3
	.long	0x37e9
	.secrel32	.LLST51
	.secrel32	.LVUS51
	.uleb128 0x3
	.long	0x37f5
	.secrel32	.LLST52
	.secrel32	.LVUS52
	.uleb128 0x3
	.long	0x3800
	.secrel32	.LLST51
	.secrel32	.LVUS51
	.byte	0
	.byte	0
	.uleb128 0x7
	.quad	.LVL51
	.long	0x754
	.uleb128 0x7
	.quad	.LVL52
	.long	0x754
	.byte	0
	.uleb128 0x26
	.ascii "memset\0"
	.ascii "__builtin_memset\0"
	.uleb128 0x26
	.ascii "memcpy\0"
	.ascii "__builtin_memcpy\0"
	.uleb128 0x26
	.ascii "putchar\0"
	.ascii "__builtin_putchar\0"
	.uleb128 0x26
	.ascii "puts\0"
	.ascii "__builtin_puts\0"
	.uleb128 0x4f
	.ascii "__main\0"
	.ascii "__main\0"
	.byte	0
	.section	.debug_abbrev,"dr"
.Ldebug_abbrev0:
	.uleb128 0x1
	.uleb128 0x49
	.byte	0
	.uleb128 0x2
	.uleb128 0x18
	.uleb128 0x7e
	.uleb128 0x18
	.byte	0
	.byte	0
	.uleb128 0x2
	.uleb128 0x48
	.byte	0x1
	.uleb128 0x7d
	.uleb128 0x1
	.uleb128 0x7f
	.uleb128 0x13
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x3
	.uleb128 0x5
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x17
	.uleb128 0x2137
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x4
	.uleb128 0x34
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x5
	.uleb128 0x34
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x17
	.uleb128 0x2137
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x6
	.uleb128 0x5
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x7
	.uleb128 0x48
	.byte	0
	.uleb128 0x7d
	.uleb128 0x1
	.uleb128 0x7f
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x8
	.uleb128 0x5
	.byte	0
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x9
	.uleb128 0xd
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x38
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0xa
	.uleb128 0x5
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0xb
	.uleb128 0x24
	.byte	0
	.uleb128 0xb
	.uleb128 0xb
	.uleb128 0x3e
	.uleb128 0xb
	.uleb128 0x3
	.uleb128 0x8
	.byte	0
	.byte	0
	.uleb128 0xc
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x52
	.uleb128 0x1
	.uleb128 0x2138
	.uleb128 0x5
	.uleb128 0x55
	.uleb128 0x17
	.uleb128 0x58
	.uleb128 0xb
	.uleb128 0x59
	.uleb128 0xb
	.uleb128 0x57
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0xd
	.uleb128 0xd
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x38
	.uleb128 0x5
	.byte	0
	.byte	0
	.uleb128 0xe
	.uleb128 0x48
	.byte	0x1
	.uleb128 0x7d
	.uleb128 0x1
	.uleb128 0x7f
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0xf
	.uleb128 0x34
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x18
	.byte	0
	.byte	0
	.uleb128 0x10
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x52
	.uleb128 0x1
	.uleb128 0x2138
	.uleb128 0x5
	.uleb128 0x55
	.uleb128 0x17
	.uleb128 0x58
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x59
	.uleb128 0xb
	.uleb128 0x57
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0x11
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x55
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x12
	.uleb128 0xa
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x11
	.uleb128 0x1
	.byte	0
	.byte	0
	.uleb128 0x13
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x20
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x14
	.uleb128 0x16
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x15
	.uleb128 0xf
	.byte	0
	.uleb128 0xb
	.uleb128 0x21
	.sleb128 8
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x16
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x52
	.uleb128 0x1
	.uleb128 0x2138
	.uleb128 0x5
	.uleb128 0x55
	.uleb128 0x17
	.uleb128 0x58
	.uleb128 0x21
	.sleb128 2
	.uleb128 0x59
	.uleb128 0x5
	.uleb128 0x57
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x17
	.uleb128 0x5
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x17
	.uleb128 0x2137
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x18
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x52
	.uleb128 0x1
	.uleb128 0x2138
	.uleb128 0x5
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x58
	.uleb128 0xb
	.uleb128 0x59
	.uleb128 0xb
	.uleb128 0x57
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x19
	.uleb128 0xa
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 2
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 1
	.byte	0
	.byte	0
	.uleb128 0x1a
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3f
	.uleb128 0x19
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x3c
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x1b
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3f
	.uleb128 0x19
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x3c
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x1c
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x52
	.uleb128 0x1
	.uleb128 0x2138
	.uleb128 0x5
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x58
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x59
	.uleb128 0xb
	.uleb128 0x57
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0x1d
	.uleb128 0xa
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 2
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 1
	.byte	0
	.byte	0
	.uleb128 0x1e
	.uleb128 0xb
	.byte	0x1
	.byte	0
	.byte	0
	.uleb128 0x1f
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 13
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x20
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x20
	.uleb128 0x5
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x18
	.byte	0
	.byte	0
	.uleb128 0x21
	.uleb128 0x34
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x17
	.uleb128 0x2137
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x22
	.uleb128 0x13
	.byte	0x1
	.uleb128 0xb
	.uleb128 0xb
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 9
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x23
	.uleb128 0x1
	.byte	0x1
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x24
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x55
	.uleb128 0x17
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x25
	.uleb128 0x34
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x18
	.byte	0
	.byte	0
	.uleb128 0x26
	.uleb128 0x2e
	.byte	0
	.uleb128 0x3f
	.uleb128 0x19
	.uleb128 0x3c
	.uleb128 0x19
	.uleb128 0x6e
	.uleb128 0x8
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 12
	.uleb128 0x3b
	.uleb128 0x21
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0x27
	.uleb128 0x16
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 7
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x28
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x55
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x29
	.uleb128 0x34
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x2a
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x2b
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 13
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x40
	.uleb128 0x18
	.uleb128 0x7a
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x2c
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x40
	.uleb128 0x18
	.uleb128 0x7a
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x2d
	.uleb128 0x37
	.byte	0
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x2e
	.uleb128 0xd
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 7
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 13
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x38
	.uleb128 0x21
	.sleb128 0
	.byte	0
	.byte	0
	.uleb128 0x2f
	.uleb128 0xd
	.byte	0
	.uleb128 0x3
	.uleb128 0xe
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 7
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0x21
	.sleb128 12
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x38
	.uleb128 0x21
	.sleb128 4
	.byte	0
	.byte	0
	.uleb128 0x30
	.uleb128 0xd
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 7
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x31
	.uleb128 0x21
	.byte	0
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2f
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0x32
	.uleb128 0x21
	.byte	0
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2f
	.uleb128 0x5
	.byte	0
	.byte	0
	.uleb128 0x33
	.uleb128 0x18
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x34
	.uleb128 0x5
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 2
	.uleb128 0x3b
	.uleb128 0x21
	.sleb128 429
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x17
	.uleb128 0x2137
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x35
	.uleb128 0x34
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 2
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x17
	.uleb128 0x2137
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x36
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x37
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x58
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x59
	.uleb128 0xb
	.uleb128 0x57
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0x38
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0x21
	.sleb128 1
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x40
	.uleb128 0x18
	.uleb128 0x7a
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x39
	.uleb128 0x11
	.byte	0x1
	.uleb128 0x25
	.uleb128 0x8
	.uleb128 0x13
	.uleb128 0xb
	.uleb128 0x3
	.uleb128 0x1f
	.uleb128 0x1b
	.uleb128 0x1f
	.uleb128 0x55
	.uleb128 0x17
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x10
	.uleb128 0x17
	.byte	0
	.byte	0
	.uleb128 0x3a
	.uleb128 0x26
	.byte	0
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x3b
	.uleb128 0x13
	.byte	0x1
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0xb
	.uleb128 0xb
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x3c
	.uleb128 0xf
	.byte	0
	.uleb128 0xb
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0x3d
	.uleb128 0x26
	.byte	0
	.byte	0
	.byte	0
	.uleb128 0x3e
	.uleb128 0x13
	.byte	0x1
	.uleb128 0xb
	.uleb128 0xb
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x89
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x3f
	.uleb128 0x13
	.byte	0x1
	.uleb128 0xb
	.uleb128 0xb
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x40
	.uleb128 0x17
	.byte	0x1
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0xb
	.uleb128 0xb
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x41
	.uleb128 0xd
	.byte	0
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x42
	.uleb128 0xd
	.byte	0
	.uleb128 0x3
	.uleb128 0xe
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x38
	.uleb128 0xb
	.byte	0
	.byte	0
	.uleb128 0x43
	.uleb128 0x13
	.byte	0x1
	.uleb128 0xb
	.uleb128 0x6
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x44
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3f
	.uleb128 0x19
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x3c
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x45
	.uleb128 0x2e
	.byte	0x1
	.uleb128 0x3f
	.uleb128 0x19
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x27
	.uleb128 0x19
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x40
	.uleb128 0x18
	.uleb128 0x7a
	.uleb128 0x19
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x46
	.uleb128 0x34
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.uleb128 0x2
	.uleb128 0x18
	.byte	0
	.byte	0
	.uleb128 0x47
	.uleb128 0x34
	.byte	0
	.uleb128 0x3
	.uleb128 0x8
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0x5
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x48
	.uleb128 0xa
	.byte	0
	.uleb128 0x31
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x49
	.uleb128 0x1d
	.byte	0x1
	.uleb128 0x31
	.uleb128 0x13
	.uleb128 0x52
	.uleb128 0x1
	.uleb128 0x2138
	.uleb128 0x5
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x58
	.uleb128 0xb
	.uleb128 0x59
	.uleb128 0x5
	.uleb128 0x57
	.uleb128 0xb
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x4a
	.uleb128 0x48
	.byte	0
	.uleb128 0x7d
	.uleb128 0x1
	.uleb128 0x82
	.uleb128 0x19
	.uleb128 0x7f
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x4b
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x4c
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x55
	.uleb128 0x17
	.uleb128 0x1
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x4d
	.uleb128 0xb
	.byte	0x1
	.uleb128 0x11
	.uleb128 0x1
	.uleb128 0x12
	.uleb128 0x7
	.byte	0
	.byte	0
	.uleb128 0x4e
	.uleb128 0x5
	.byte	0
	.uleb128 0x3
	.uleb128 0xe
	.uleb128 0x3a
	.uleb128 0xb
	.uleb128 0x3b
	.uleb128 0xb
	.uleb128 0x39
	.uleb128 0xb
	.uleb128 0x49
	.uleb128 0x13
	.byte	0
	.byte	0
	.uleb128 0x4f
	.uleb128 0x2e
	.byte	0
	.uleb128 0x3f
	.uleb128 0x19
	.uleb128 0x3c
	.uleb128 0x19
	.uleb128 0x6e
	.uleb128 0x8
	.uleb128 0x3
	.uleb128 0x8
	.byte	0
	.byte	0
	.byte	0
	.section	.debug_loclists,"dr"
	.long	.Ldebug_loc3-.Ldebug_loc2
.Ldebug_loc2:
	.word	0x5
	.byte	0x8
	.byte	0
	.long	0
.Ldebug_loc0:
.LVUS76:
	.uleb128 0
	.uleb128 .LVU328
	.uleb128 .LVU328
	.uleb128 .LVU351
	.uleb128 .LVU351
	.uleb128 .LVU381
	.uleb128 .LVU381
	.uleb128 .LVU471
	.uleb128 .LVU471
	.uleb128 .LVU484
	.uleb128 .LVU484
	.uleb128 .LVU485
	.uleb128 .LVU485
	.uleb128 .LVU494
	.uleb128 .LVU494
	.uleb128 .LVU686
	.uleb128 .LVU686
	.uleb128 .LVU690
	.uleb128 .LVU690
	.uleb128 0
.LLST76:
	.byte	0x6
	.quad	.LVL84
	.byte	0x4
	.uleb128 .LVL84-.LVL84
	.uleb128 .LVL85-1-.LVL84
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL85-1-.LVL84
	.uleb128 .LVL91-.LVL84
	.uleb128 0x1
	.byte	0x56
	.byte	0x4
	.uleb128 .LVL91-.LVL84
	.uleb128 .LVL102-.LVL84
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL102-.LVL84
	.uleb128 .LVL132-.LVL84
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL132-.LVL84
	.uleb128 .LVL136-.LVL84
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL136-.LVL84
	.uleb128 .LVL137-.LVL84
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL137-.LVL84
	.uleb128 .LVL140-.LVL84
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL140-.LVL84
	.uleb128 .LVL184-.LVL84
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL184-.LVL84
	.uleb128 .LVL185-.LVL84
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL185-.LVL84
	.uleb128 .LFE7032-.LVL84
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0
.LVUS77:
	.uleb128 0
	.uleb128 .LVU328
	.uleb128 .LVU328
	.uleb128 .LVU345
	.uleb128 .LVU345
	.uleb128 .LVU350
	.uleb128 .LVU350
	.uleb128 .LVU351
	.uleb128 .LVU351
	.uleb128 0
.LLST77:
	.byte	0x6
	.quad	.LVL84
	.byte	0x4
	.uleb128 .LVL84-.LVL84
	.uleb128 .LVL85-1-.LVL84
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL85-1-.LVL84
	.uleb128 .LVL88-.LVL84
	.uleb128 0x1
	.byte	0x5e
	.byte	0x4
	.uleb128 .LVL88-.LVL84
	.uleb128 .LVL90-.LVL84
	.uleb128 0x3
	.byte	0x7e
	.sleb128 -16
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL90-.LVL84
	.uleb128 .LVL91-.LVL84
	.uleb128 0x3
	.byte	0x75
	.sleb128 -16
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL91-.LVL84
	.uleb128 .LFE7032-.LVL84
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS78:
	.uleb128 .LVU387
	.uleb128 .LVU394
	.uleb128 .LVU394
	.uleb128 .LVU471
	.uleb128 .LVU494
	.uleb128 .LVU611
	.uleb128 .LVU611
	.uleb128 .LVU672
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU681
	.uleb128 .LVU683
	.uleb128 .LVU683
	.uleb128 .LVU686
	.uleb128 .LVU690
	.uleb128 .LVU696
	.uleb128 .LVU696
	.uleb128 .LVU701
	.uleb128 .LVU701
	.uleb128 .LVU708
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU709
	.uleb128 .LVU715
	.uleb128 .LVU715
	.uleb128 .LVU718
	.uleb128 .LVU718
	.uleb128 .LVU727
	.uleb128 .LVU727
	.uleb128 0
.LLST78:
	.byte	0x6
	.quad	.LVL105
	.byte	0x4
	.uleb128 .LVL105-.LVL105
	.uleb128 .LVL107-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL107-.LVL105
	.uleb128 .LVL132-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0x4
	.uleb128 .LVL140-.LVL105
	.uleb128 .LVL153-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL153-.LVL105
	.uleb128 .LVL179-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0x4
	.uleb128 .LVL179-.LVL105
	.uleb128 .LVL181-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL181-.LVL105
	.uleb128 .LVL183-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0x4
	.uleb128 .LVL183-.LVL105
	.uleb128 .LVL184-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL185-.LVL105
	.uleb128 .LVL186-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL186-.LVL105
	.uleb128 .LVL188-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0x4
	.uleb128 .LVL188-.LVL105
	.uleb128 .LVL191-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL191-.LVL105
	.uleb128 .LVL192-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0x4
	.uleb128 .LVL192-.LVL105
	.uleb128 .LVL193-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL193-.LVL105
	.uleb128 .LVL194-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0x4
	.uleb128 .LVL194-.LVL105
	.uleb128 .LVL196-.LVL105
	.uleb128 0x1
	.byte	0x61
	.byte	0x4
	.uleb128 .LVL196-.LVL105
	.uleb128 .LFE7032-.LVL105
	.uleb128 0x1
	.byte	0x68
	.byte	0
.LVUS79:
	.uleb128 .LVU401
	.uleb128 .LVU471
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU683
	.uleb128 .LVU708
	.uleb128 .LVU709
.LLST79:
	.byte	0x6
	.quad	.LVL110
	.byte	0x4
	.uleb128 .LVL110-.LVL110
	.uleb128 .LVL132-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL157-.LVL110
	.uleb128 .LVL179-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL181-.LVL110
	.uleb128 .LVL183-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL191-.LVL110
	.uleb128 .LVL192-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0
.LVUS81:
	.uleb128 .LVU332
	.uleb128 .LVU338
	.uleb128 .LVU338
	.uleb128 .LVU339
.LLST81:
	.byte	0x6
	.quad	.LVL86
	.byte	0x4
	.uleb128 .LVL86-.LVL86
	.uleb128 .LVL86-.LVL86
	.uleb128 0xa
	.byte	0x93
	.uleb128 0x18
	.byte	0x30
	.byte	0x9f
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x16488
	.byte	0x4
	.uleb128 .LVL86-.LVL86
	.uleb128 .LVL87-.LVL86
	.uleb128 0xb
	.byte	0x93
	.uleb128 0x18
	.byte	0x8
	.byte	0x40
	.byte	0x9f
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x16488
	.byte	0
.LVUS83:
	.uleb128 .LVU341
	.uleb128 .LVU348
	.uleb128 .LVU348
	.uleb128 .LVU381
	.uleb128 .LVU471
	.uleb128 .LVU482
	.uleb128 .LVU485
	.uleb128 .LVU494
	.uleb128 .LVU686
	.uleb128 .LVU690
.LLST83:
	.byte	0x6
	.quad	.LVL87
	.byte	0x4
	.uleb128 .LVL87-.LVL87
	.uleb128 .LVL89-.LVL87
	.uleb128 0x1
	.byte	0x55
	.byte	0x4
	.uleb128 .LVL89-.LVL87
	.uleb128 .LVL102-.LVL87
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183208
	.byte	0x4
	.uleb128 .LVL132-.LVL87
	.uleb128 .LVL135-.LVL87
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183208
	.byte	0x4
	.uleb128 .LVL137-.LVL87
	.uleb128 .LVL140-.LVL87
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183208
	.byte	0x4
	.uleb128 .LVL184-.LVL87
	.uleb128 .LVL185-.LVL87
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183208
	.byte	0
.LVUS84:
	.uleb128 .LVU341
	.uleb128 .LVU351
	.uleb128 .LVU351
	.uleb128 .LVU381
	.uleb128 .LVU471
	.uleb128 .LVU482
	.uleb128 .LVU485
	.uleb128 .LVU494
	.uleb128 .LVU686
	.uleb128 .LVU690
.LLST84:
	.byte	0x6
	.quad	.LVL87
	.byte	0x4
	.uleb128 .LVL87-.LVL87
	.uleb128 .LVL91-.LVL87
	.uleb128 0x1
	.byte	0x56
	.byte	0x4
	.uleb128 .LVL91-.LVL87
	.uleb128 .LVL102-.LVL87
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL132-.LVL87
	.uleb128 .LVL135-.LVL87
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL137-.LVL87
	.uleb128 .LVL140-.LVL87
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL184-.LVL87
	.uleb128 .LVL185-.LVL87
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS85:
	.uleb128 .LVU341
	.uleb128 .LVU345
	.uleb128 .LVU345
	.uleb128 .LVU350
	.uleb128 .LVU350
	.uleb128 .LVU351
	.uleb128 .LVU351
	.uleb128 .LVU381
	.uleb128 .LVU471
	.uleb128 .LVU482
	.uleb128 .LVU485
	.uleb128 .LVU494
	.uleb128 .LVU686
	.uleb128 .LVU690
.LLST85:
	.byte	0x6
	.quad	.LVL87
	.byte	0x4
	.uleb128 .LVL87-.LVL87
	.uleb128 .LVL88-.LVL87
	.uleb128 0x1
	.byte	0x5e
	.byte	0x4
	.uleb128 .LVL88-.LVL87
	.uleb128 .LVL90-.LVL87
	.uleb128 0x3
	.byte	0x7e
	.sleb128 -16
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL90-.LVL87
	.uleb128 .LVL91-.LVL87
	.uleb128 0x3
	.byte	0x75
	.sleb128 -16
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL91-.LVL87
	.uleb128 .LVL102-.LVL87
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL132-.LVL87
	.uleb128 .LVL135-.LVL87
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL137-.LVL87
	.uleb128 .LVL140-.LVL87
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL184-.LVL87
	.uleb128 .LVL185-.LVL87
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS86:
	.uleb128 .LVU344
	.uleb128 .LVU351
	.uleb128 .LVU351
	.uleb128 .LVU355
	.uleb128 .LVU355
	.uleb128 .LVU356
	.uleb128 .LVU356
	.uleb128 .LVU377
	.uleb128 .LVU377
	.uleb128 .LVU379
	.uleb128 .LVU471
	.uleb128 .LVU482
	.uleb128 .LVU485
	.uleb128 .LVU494
	.uleb128 .LVU686
	.uleb128 .LVU690
.LLST86:
	.byte	0x6
	.quad	.LVL87
	.byte	0x4
	.uleb128 .LVL87-.LVL87
	.uleb128 .LVL91-.LVL87
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL91-.LVL87
	.uleb128 .LVL92-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL92-.LVL87
	.uleb128 .LVL93-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL93-.LVL87
	.uleb128 .LVL100-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL100-.LVL87
	.uleb128 .LVL101-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 -3
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL132-.LVL87
	.uleb128 .LVL135-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL137-.LVL87
	.uleb128 .LVL140-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL184-.LVL87
	.uleb128 .LVL185-.LVL87
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0
.LVUS88:
	.uleb128 .LVU351
	.uleb128 .LVU357
	.uleb128 .LVU364
	.uleb128 .LVU366
	.uleb128 .LVU366
	.uleb128 .LVU381
	.uleb128 .LVU471
	.uleb128 .LVU482
	.uleb128 .LVU485
	.uleb128 .LVU494
	.uleb128 .LVU686
	.uleb128 .LVU690
.LLST88:
	.byte	0x6
	.quad	.LVL91
	.byte	0x4
	.uleb128 .LVL91-.LVL91
	.uleb128 .LVL94-.LVL91
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL96-.LVL91
	.uleb128 .LVL97-.LVL91
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL97-.LVL91
	.uleb128 .LVL102-.LVL91
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL132-.LVL91
	.uleb128 .LVL135-.LVL91
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL137-.LVL91
	.uleb128 .LVL140-.LVL91
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL184-.LVL91
	.uleb128 .LVL185-.LVL91
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS90:
	.uleb128 .LVU391
	.uleb128 .LVU394
	.uleb128 .LVU683
	.uleb128 .LVU686
.LLST90:
	.byte	0x6
	.quad	.LVL106
	.byte	0x4
	.uleb128 .LVL106-.LVL106
	.uleb128 .LVL107-.LVL106
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL183-.LVL106
	.uleb128 .LVL184-.LVL106
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS91:
	.uleb128 .LVU391
	.uleb128 .LVU394
	.uleb128 .LVU683
	.uleb128 .LVU686
.LLST91:
	.byte	0x6
	.quad	.LVL106
	.byte	0x4
	.uleb128 .LVL106-.LVL106
	.uleb128 .LVL107-.LVL106
	.uleb128 0xa
	.byte	0x3
	.quad	.LC18
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL183-.LVL106
	.uleb128 .LVL184-.LVL106
	.uleb128 0xa
	.byte	0x3
	.quad	.LC18
	.byte	0x9f
	.byte	0
.LVUS93:
	.uleb128 .LVU402
	.uleb128 .LVU471
	.uleb128 .LVU627
	.uleb128 .LVU663
	.uleb128 .LVU667
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU683
	.uleb128 .LVU708
	.uleb128 .LVU709
.LLST93:
	.byte	0x6
	.quad	.LVL110
	.byte	0x4
	.uleb128 .LVL110-.LVL110
	.uleb128 .LVL132-.LVL110
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL157-.LVL110
	.uleb128 .LVL172-.LVL110
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL173-.LVL110
	.uleb128 .LVL179-.LVL110
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL181-.LVL110
	.uleb128 .LVL183-.LVL110
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL191-.LVL110
	.uleb128 .LVL192-.LVL110
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS94:
	.uleb128 .LVU402
	.uleb128 .LVU471
	.uleb128 .LVU627
	.uleb128 .LVU663
	.uleb128 .LVU667
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU683
	.uleb128 .LVU708
	.uleb128 .LVU709
.LLST94:
	.byte	0x6
	.quad	.LVL110
	.byte	0x4
	.uleb128 .LVL110-.LVL110
	.uleb128 .LVL132-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL157-.LVL110
	.uleb128 .LVL172-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL173-.LVL110
	.uleb128 .LVL179-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL181-.LVL110
	.uleb128 .LVL183-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0x4
	.uleb128 .LVL191-.LVL110
	.uleb128 .LVL192-.LVL110
	.uleb128 0x1
	.byte	0x67
	.byte	0
.LVUS95:
	.uleb128 .LVU405
	.uleb128 .LVU411
	.uleb128 .LVU411
	.uleb128 .LVU418
	.uleb128 .LVU632
	.uleb128 .LVU635
	.uleb128 .LVU636
	.uleb128 .LVU660
	.uleb128 .LVU667
	.uleb128 .LVU668
	.uleb128 .LVU670
	.uleb128 .LVU672
	.uleb128 .LVU708
	.uleb128 .LVU709
.LLST95:
	.byte	0x6
	.quad	.LVL110
	.byte	0x4
	.uleb128 .LVL110-.LVL110
	.uleb128 .LVL111-.LVL110
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL111-.LVL110
	.uleb128 .LVL114-.LVL110
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL161-.LVL110
	.uleb128 .LVL162-.LVL110
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL162-.LVL110
	.uleb128 .LVL170-.LVL110
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL173-.LVL110
	.uleb128 .LVL174-.LVL110
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL177-.LVL110
	.uleb128 .LVL179-.LVL110
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL191-.LVL110
	.uleb128 .LVL192-.LVL110
	.uleb128 0x1
	.byte	0x50
	.byte	0
.LVUS97:
	.uleb128 .LVU407
	.uleb128 .LVU411
	.uleb128 .LVU411
	.uleb128 .LVU418
	.uleb128 .LVU632
	.uleb128 .LVU646
	.uleb128 .LVU646
	.uleb128 .LVU660
	.uleb128 .LVU667
	.uleb128 .LVU669
	.uleb128 .LVU669
	.uleb128 .LVU670
	.uleb128 .LVU670
	.uleb128 .LVU672
	.uleb128 .LVU708
	.uleb128 .LVU709
.LLST97:
	.byte	0x6
	.quad	.LVL110
	.byte	0x4
	.uleb128 .LVL110-.LVL110
	.uleb128 .LVL111-.LVL110
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL111-.LVL110
	.uleb128 .LVL114-.LVL110
	.uleb128 0x1
	.byte	0x56
	.byte	0x4
	.uleb128 .LVL161-.LVL110
	.uleb128 .LVL166-.LVL110
	.uleb128 0x1
	.byte	0x56
	.byte	0x4
	.uleb128 .LVL166-.LVL110
	.uleb128 .LVL170-.LVL110
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL173-.LVL110
	.uleb128 .LVL175-.LVL110
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL175-.LVL110
	.uleb128 .LVL177-.LVL110
	.uleb128 0x1
	.byte	0x56
	.byte	0x4
	.uleb128 .LVL177-.LVL110
	.uleb128 .LVL179-.LVL110
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL191-.LVL110
	.uleb128 .LVL192-.LVL110
	.uleb128 0x1
	.byte	0x56
	.byte	0
.LVUS98:
	.uleb128 .LVU407
	.uleb128 .LVU411
	.uleb128 .LVU415
	.uleb128 .LVU416
	.uleb128 .LVU417
	.uleb128 .LVU418
	.uleb128 .LVU648
	.uleb128 .LVU653
	.uleb128 .LVU654
	.uleb128 .LVU660
	.uleb128 .LVU667
	.uleb128 .LVU668
	.uleb128 .LVU670
	.uleb128 .LVU671
	.uleb128 .LVU671
	.uleb128 .LVU672
.LLST98:
	.byte	0x6
	.quad	.LVL110
	.byte	0x4
	.uleb128 .LVL110-.LVL110
	.uleb128 .LVL111-.LVL110
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL112-.LVL110
	.uleb128 .LVL113-.LVL110
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL113-.LVL110
	.uleb128 .LVL114-.LVL110
	.uleb128 0x3
	.byte	0x73
	.sleb128 1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL167-.LVL110
	.uleb128 .LVL168-.LVL110
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL169-.LVL110
	.uleb128 .LVL170-.LVL110
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL173-.LVL110
	.uleb128 .LVL174-.LVL110
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL177-.LVL110
	.uleb128 .LVL178-.LVL110
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL178-.LVL110
	.uleb128 .LVL179-.LVL110
	.uleb128 0x3
	.byte	0x74
	.sleb128 1
	.byte	0x9f
	.byte	0
.LVUS99:
	.uleb128 .LVU426
	.uleb128 .LVU431
	.uleb128 .LVU431
	.uleb128 .LVU433
	.uleb128 .LVU438
	.uleb128 .LVU439
.LLST99:
	.byte	0x6
	.quad	.LVL116
	.byte	0x4
	.uleb128 .LVL116-.LVL116
	.uleb128 .LVL117-.LVL116
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL117-.LVL116
	.uleb128 .LVL118-.LVL116
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL119-.LVL116
	.uleb128 .LVL120-.LVL116
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS101:
	.uleb128 .LVU448
	.uleb128 .LVU457
	.uleb128 .LVU462
	.uleb128 .LVU471
	.uleb128 .LVU627
	.uleb128 .LVU630
	.uleb128 .LVU630
	.uleb128 .LVU632
.LLST101:
	.byte	0x6
	.quad	.LVL122
	.byte	0x4
	.uleb128 .LVL122-.LVL122
	.uleb128 .LVL126-.LVL122
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL127-.LVL122
	.uleb128 .LVL132-.LVL122
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL157-.LVL122
	.uleb128 .LVL159-.LVL122
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL159-.LVL122
	.uleb128 .LVL161-.LVL122
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS103:
	.uleb128 .LVU452
	.uleb128 .LVU453
	.uleb128 .LVU453
	.uleb128 .LVU455
	.uleb128 .LVU455
	.uleb128 .LVU457
	.uleb128 .LVU464
	.uleb128 .LVU466
	.uleb128 .LVU466
	.uleb128 .LVU469
	.uleb128 .LVU469
	.uleb128 .LVU471
	.uleb128 .LVU627
	.uleb128 .LVU629
	.uleb128 .LVU630
	.uleb128 .LVU631
	.uleb128 .LVU631
	.uleb128 .LVU632
.LLST103:
	.byte	0x6
	.quad	.LVL123
	.byte	0x4
	.uleb128 .LVL123-.LVL123
	.uleb128 .LVL124-.LVL123
	.uleb128 0xb
	.byte	0x73
	.sleb128 0
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x59
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL124-.LVL123
	.uleb128 .LVL125-1-.LVL123
	.uleb128 0xc
	.byte	0x73
	.sleb128 0
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x59
	.byte	0x93
	.uleb128 0x8
	.byte	0x56
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL125-1-.LVL123
	.uleb128 .LVL126-.LVL123
	.uleb128 0x5
	.byte	0x93
	.uleb128 0x10
	.byte	0x56
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL128-.LVL123
	.uleb128 .LVL129-.LVL123
	.uleb128 0x6
	.byte	0x73
	.sleb128 0
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x17
	.byte	0x4
	.uleb128 .LVL129-.LVL123
	.uleb128 .LVL130-1-.LVL123
	.uleb128 0xd
	.byte	0x73
	.sleb128 0
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x59
	.byte	0x93
	.uleb128 0x8
	.byte	0x73
	.sleb128 16
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL130-1-.LVL123
	.uleb128 .LVL132-.LVL123
	.uleb128 0x5
	.byte	0x93
	.uleb128 0x10
	.byte	0x56
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL157-.LVL123
	.uleb128 .LVL158-1-.LVL123
	.uleb128 0xd
	.byte	0x73
	.sleb128 0
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x59
	.byte	0x93
	.uleb128 0x8
	.byte	0x73
	.sleb128 16
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL159-.LVL123
	.uleb128 .LVL160-1-.LVL123
	.uleb128 0xc
	.byte	0x73
	.sleb128 0
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x59
	.byte	0x93
	.uleb128 0x8
	.byte	0x56
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL160-1-.LVL123
	.uleb128 .LVL161-.LVL123
	.uleb128 0x5
	.byte	0x93
	.uleb128 0x10
	.byte	0x56
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS105:
	.uleb128 .LVU507
	.uleb128 .LVU626
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST105:
	.byte	0x6
	.quad	.LVL141
	.byte	0x4
	.uleb128 .LVL141-.LVL141
	.uleb128 .LVL156-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL141
	.uleb128 .LVL181-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL141
	.uleb128 .LVL191-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL141
	.uleb128 .LFE7032-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS108:
	.uleb128 .LVU506
	.uleb128 .LVU626
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST108:
	.byte	0x6
	.quad	.LVL141
	.byte	0x4
	.uleb128 .LVL141-.LVL141
	.uleb128 .LVL156-.LVL141
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL141
	.uleb128 .LVL181-.LVL141
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL141
	.uleb128 .LVL191-.LVL141
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL141
	.uleb128 .LFE7032-.LVL141
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS109:
	.uleb128 .LVU506
	.uleb128 .LVU626
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST109:
	.byte	0x6
	.quad	.LVL141
	.byte	0x4
	.uleb128 .LVL141-.LVL141
	.uleb128 .LVL156-.LVL141
	.uleb128 0x6
	.byte	0xa0
	.secrel32	.Ldebug_info0+2162
	.sleb128 0
	.byte	0x4
	.uleb128 .LVL179-.LVL141
	.uleb128 .LVL181-.LVL141
	.uleb128 0x6
	.byte	0xa0
	.secrel32	.Ldebug_info0+2162
	.sleb128 0
	.byte	0x4
	.uleb128 .LVL185-.LVL141
	.uleb128 .LVL191-.LVL141
	.uleb128 0x6
	.byte	0xa0
	.secrel32	.Ldebug_info0+2162
	.sleb128 0
	.byte	0x4
	.uleb128 .LVL192-.LVL141
	.uleb128 .LFE7032-.LVL141
	.uleb128 0x6
	.byte	0xa0
	.secrel32	.Ldebug_info0+2162
	.sleb128 0
	.byte	0
.LVUS110:
	.uleb128 .LVU508
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST110:
	.byte	0x6
	.quad	.LVL141
	.byte	0x4
	.uleb128 .LVL141-.LVL141
	.uleb128 .LVL157-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL141
	.uleb128 .LVL181-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL141
	.uleb128 .LVL191-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL141
	.uleb128 .LFE7032-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS111:
	.uleb128 .LVU509
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU699
	.uleb128 .LVU706
	.uleb128 .LVU706
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU718
	.uleb128 .LVU718
	.uleb128 0
.LLST111:
	.byte	0x6
	.quad	.LVL141
	.byte	0x4
	.uleb128 .LVL141-.LVL141
	.uleb128 .LVL155-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL141
	.uleb128 .LVL181-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL187-.LVL141
	.uleb128 .LVL190-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL190-.LVL141
	.uleb128 .LVL191-.LVL141
	.uleb128 0x6
	.byte	0xc
	.long	0x186a0
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL141
	.uleb128 .LVL194-.LVL141
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL194-.LVL141
	.uleb128 .LFE7032-.LVL141
	.uleb128 0x6
	.byte	0xc
	.long	0x186a0
	.byte	0x9f
	.byte	0
.LVUS112:
	.uleb128 .LVU522
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST112:
	.byte	0x6
	.quad	.LVL142
	.byte	0x4
	.uleb128 .LVL142-.LVL142
	.uleb128 .LVL157-.LVL142
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL142
	.uleb128 .LVL181-.LVL142
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL142
	.uleb128 .LVL191-.LVL142
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL142
	.uleb128 .LFE7032-.LVL142
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS113:
	.uleb128 .LVU525
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU938
	.uleb128 .LVU938
	.uleb128 .LVU939
	.uleb128 .LVU939
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1551
.LLST113:
	.byte	0x6
	.quad	.LVL143
	.byte	0x4
	.uleb128 .LVL143-.LVL143
	.uleb128 .LVL155-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL143
	.uleb128 .LVL181-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL143
	.uleb128 .LVL191-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL143
	.uleb128 .LVL243-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL243-.LVL143
	.uleb128 .LVL244-1-.LVL143
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL244-1-.LVL143
	.uleb128 .LVL273-.LVL143
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x4
	.uleb128 .LVL274-.LVL143
	.uleb128 .LVL423-.LVL143
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x4
	.uleb128 .LVL426-.LVL143
	.uleb128 .LVL427-.LVL143
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0
.LVUS114:
	.uleb128 .LVU526
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU974
	.uleb128 .LVU1050
	.uleb128 .LVU1059
	.uleb128 .LVU1181
	.uleb128 .LVU1181
	.uleb128 .LVU1195
	.uleb128 .LVU1203
	.uleb128 .LVU1204
	.uleb128 .LVU1212
	.uleb128 .LVU1213
	.uleb128 .LVU1221
	.uleb128 .LVU1222
	.uleb128 .LVU1223
	.uleb128 .LVU1224
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
	.uleb128 .LVU1231
	.uleb128 .LVU1232
	.uleb128 .LVU1233
	.uleb128 .LVU1234
	.uleb128 .LVU1235
	.uleb128 .LVU1236
	.uleb128 .LVU1244
	.uleb128 .LVU1245
	.uleb128 .LVU1246
	.uleb128 .LVU1247
	.uleb128 .LVU1248
	.uleb128 .LVU1249
	.uleb128 .LVU1257
	.uleb128 .LVU1258
	.uleb128 .LVU1259
	.uleb128 .LVU1268
	.uleb128 .LVU1269
	.uleb128 .LVU1270
	.uleb128 .LVU1271
	.uleb128 .LVU1273
	.uleb128 .LVU1281
	.uleb128 .LVU1282
	.uleb128 .LVU1283
	.uleb128 .LVU1284
	.uleb128 .LVU1292
	.uleb128 .LVU1293
	.uleb128 .LVU1294
	.uleb128 .LVU1295
	.uleb128 .LVU1303
	.uleb128 .LVU1304
	.uleb128 .LVU1305
	.uleb128 .LVU1306
	.uleb128 .LVU1314
	.uleb128 .LVU1315
	.uleb128 .LVU1316
	.uleb128 .LVU1317
	.uleb128 .LVU1318
	.uleb128 .LVU1319
	.uleb128 .LVU1320
	.uleb128 .LVU1321
	.uleb128 .LVU1329
	.uleb128 .LVU1330
	.uleb128 .LVU1331
	.uleb128 .LVU1332
	.uleb128 .LVU1333
	.uleb128 .LVU1334
	.uleb128 .LVU1342
	.uleb128 .LVU1343
	.uleb128 .LVU1344
	.uleb128 .LVU1345
	.uleb128 .LVU1346
	.uleb128 .LVU1347
	.uleb128 .LVU1398
	.uleb128 .LVU1399
	.uleb128 .LVU1420
	.uleb128 .LVU1421
	.uleb128 .LVU1422
	.uleb128 .LVU1423
.LLST114:
	.byte	0x6
	.quad	.LVL143
	.byte	0x4
	.uleb128 .LVL143-.LVL143
	.uleb128 .LVL155-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL143
	.uleb128 .LVL181-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL143
	.uleb128 .LVL191-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL143
	.uleb128 .LVL246-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL143
	.uleb128 .LVL249-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL143
	.uleb128 .LVL251-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL253-.LVL143
	.uleb128 .LVL271-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL276-.LVL143
	.uleb128 .LVL309-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL309-.LVL143
	.uleb128 .LVL313-.LVL143
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL314-.LVL143
	.uleb128 .LVL315-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL317-.LVL143
	.uleb128 .LVL318-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL319-.LVL143
	.uleb128 .LVL320-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL321-.LVL143
	.uleb128 .LVL322-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL323-.LVL143
	.uleb128 .LVL324-.LVL143
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL325-.LVL143
	.uleb128 .LVL326-.LVL143
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL327-.LVL143
	.uleb128 .LVL328-.LVL143
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL329-.LVL143
	.uleb128 .LVL330-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL331-.LVL143
	.uleb128 .LVL332-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL333-.LVL143
	.uleb128 .LVL334-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL336-.LVL143
	.uleb128 .LVL337-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL338-.LVL143
	.uleb128 .LVL339-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL340-.LVL143
	.uleb128 .LVL341-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL342-.LVL143
	.uleb128 .LVL343-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL344-.LVL143
	.uleb128 .LVL347-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL348-.LVL143
	.uleb128 .LVL349-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL350-.LVL143
	.uleb128 .LVL351-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL352-.LVL143
	.uleb128 .LVL353-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL354-.LVL143
	.uleb128 .LVL355-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL356-.LVL143
	.uleb128 .LVL357-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL358-.LVL143
	.uleb128 .LVL359-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL360-.LVL143
	.uleb128 .LVL361-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL362-.LVL143
	.uleb128 .LVL363-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL364-.LVL143
	.uleb128 .LVL365-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL366-.LVL143
	.uleb128 .LVL367-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL368-.LVL143
	.uleb128 .LVL369-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL370-.LVL143
	.uleb128 .LVL371-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL372-.LVL143
	.uleb128 .LVL373-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL374-.LVL143
	.uleb128 .LVL375-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL376-.LVL143
	.uleb128 .LVL377-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL378-.LVL143
	.uleb128 .LVL379-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL380-.LVL143
	.uleb128 .LVL381-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL382-.LVL143
	.uleb128 .LVL383-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL395-.LVL143
	.uleb128 .LVL396-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL400-.LVL143
	.uleb128 .LVL401-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL402-.LVL143
	.uleb128 .LVL403-.LVL143
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS115:
	.uleb128 .LVU527
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
.LLST115:
	.byte	0x6
	.quad	.LVL143
	.byte	0x4
	.uleb128 .LVL143-.LVL143
	.uleb128 .LVL155-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL143
	.uleb128 .LVL181-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL143
	.uleb128 .LVL191-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL143
	.uleb128 .LVL246-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL143
	.uleb128 .LVL249-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL143
	.uleb128 .LVL251-.LVL143
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS116:
	.uleb128 .LVU530
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1008
	.uleb128 .LVU1050
	.uleb128 .LVU1059
	.uleb128 .LVU1181
	.uleb128 .LVU1181
	.uleb128 .LVU1195
	.uleb128 .LVU1203
	.uleb128 .LVU1204
	.uleb128 .LVU1212
	.uleb128 .LVU1213
	.uleb128 .LVU1221
	.uleb128 .LVU1222
	.uleb128 .LVU1223
	.uleb128 .LVU1224
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
	.uleb128 .LVU1231
	.uleb128 .LVU1232
	.uleb128 .LVU1233
	.uleb128 .LVU1234
	.uleb128 .LVU1235
	.uleb128 .LVU1236
	.uleb128 .LVU1244
	.uleb128 .LVU1245
	.uleb128 .LVU1246
	.uleb128 .LVU1247
	.uleb128 .LVU1248
	.uleb128 .LVU1249
	.uleb128 .LVU1257
	.uleb128 .LVU1258
	.uleb128 .LVU1259
	.uleb128 .LVU1268
	.uleb128 .LVU1269
	.uleb128 .LVU1270
	.uleb128 .LVU1271
	.uleb128 .LVU1273
	.uleb128 .LVU1281
	.uleb128 .LVU1282
	.uleb128 .LVU1283
	.uleb128 .LVU1284
	.uleb128 .LVU1292
	.uleb128 .LVU1293
	.uleb128 .LVU1294
	.uleb128 .LVU1295
	.uleb128 .LVU1303
	.uleb128 .LVU1304
	.uleb128 .LVU1305
	.uleb128 .LVU1306
	.uleb128 .LVU1314
	.uleb128 .LVU1315
	.uleb128 .LVU1316
	.uleb128 .LVU1317
	.uleb128 .LVU1318
	.uleb128 .LVU1319
	.uleb128 .LVU1320
	.uleb128 .LVU1321
	.uleb128 .LVU1329
	.uleb128 .LVU1330
	.uleb128 .LVU1331
	.uleb128 .LVU1332
.LLST116:
	.byte	0x6
	.quad	.LVL144
	.byte	0x4
	.uleb128 .LVL144-.LVL144
	.uleb128 .LVL155-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL144
	.uleb128 .LVL181-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL144
	.uleb128 .LVL191-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL144
	.uleb128 .LVL246-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL144
	.uleb128 .LVL249-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL144
	.uleb128 .LVL251-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL261-.LVL144
	.uleb128 .LVL271-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL276-.LVL144
	.uleb128 .LVL309-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL309-.LVL144
	.uleb128 .LVL313-.LVL144
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL314-.LVL144
	.uleb128 .LVL315-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL317-.LVL144
	.uleb128 .LVL318-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL319-.LVL144
	.uleb128 .LVL320-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL321-.LVL144
	.uleb128 .LVL322-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL323-.LVL144
	.uleb128 .LVL324-.LVL144
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL325-.LVL144
	.uleb128 .LVL326-.LVL144
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL327-.LVL144
	.uleb128 .LVL328-.LVL144
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL329-.LVL144
	.uleb128 .LVL330-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL331-.LVL144
	.uleb128 .LVL332-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL333-.LVL144
	.uleb128 .LVL334-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL336-.LVL144
	.uleb128 .LVL337-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL338-.LVL144
	.uleb128 .LVL339-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL340-.LVL144
	.uleb128 .LVL341-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL342-.LVL144
	.uleb128 .LVL343-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL344-.LVL144
	.uleb128 .LVL347-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL348-.LVL144
	.uleb128 .LVL349-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL350-.LVL144
	.uleb128 .LVL351-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL352-.LVL144
	.uleb128 .LVL353-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL354-.LVL144
	.uleb128 .LVL355-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL356-.LVL144
	.uleb128 .LVL357-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL358-.LVL144
	.uleb128 .LVL359-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL360-.LVL144
	.uleb128 .LVL361-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL362-.LVL144
	.uleb128 .LVL363-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL364-.LVL144
	.uleb128 .LVL365-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL366-.LVL144
	.uleb128 .LVL367-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL368-.LVL144
	.uleb128 .LVL369-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL370-.LVL144
	.uleb128 .LVL371-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL372-.LVL144
	.uleb128 .LVL373-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL374-.LVL144
	.uleb128 .LVL375-.LVL144
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS117:
	.uleb128 .LVU531
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1024
	.uleb128 .LVU1025
	.uleb128 .LVU1025
	.uleb128 .LVU1049
	.uleb128 .LVU1059
	.uleb128 .LVU1085
	.uleb128 .LVU1203
	.uleb128 .LVU1205
	.uleb128 .LVU1212
	.uleb128 .LVU1225
	.uleb128 .LVU1316
	.uleb128 .LVU1331
.LLST117:
	.byte	0x6
	.quad	.LVL144
	.byte	0x4
	.uleb128 .LVL144-.LVL144
	.uleb128 .LVL155-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL144
	.uleb128 .LVL181-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL144
	.uleb128 .LVL191-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL144
	.uleb128 .LVL246-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL144
	.uleb128 .LVL249-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL144
	.uleb128 .LVL251-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL264-.LVL144
	.uleb128 .LVL265-1-.LVL144
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL265-1-.LVL144
	.uleb128 .LVL270-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL276-.LVL144
	.uleb128 .LVL282-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL314-.LVL144
	.uleb128 .LVL316-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL317-.LVL144
	.uleb128 .LVL323-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL366-.LVL144
	.uleb128 .LVL374-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS118:
	.uleb128 .LVU532
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1031
	.uleb128 .LVU1055
	.uleb128 .LVU1059
	.uleb128 .LVU1205
	.uleb128 .LVU1223
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1331
.LLST118:
	.byte	0x6
	.quad	.LVL144
	.byte	0x4
	.uleb128 .LVL144-.LVL144
	.uleb128 .LVL155-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL144
	.uleb128 .LVL181-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL144
	.uleb128 .LVL191-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL144
	.uleb128 .LVL246-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL144
	.uleb128 .LVL249-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL144
	.uleb128 .LVL251-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL267-.LVL144
	.uleb128 .LVL273-.LVL144
	.uleb128 0x2
	.byte	0x32
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL276-.LVL144
	.uleb128 .LVL316-.LVL144
	.uleb128 0x2
	.byte	0x32
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL321-.LVL144
	.uleb128 .LVL335-.LVL144
	.uleb128 0x2
	.byte	0x32
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL336-.LVL144
	.uleb128 .LVL374-.LVL144
	.uleb128 0x2
	.byte	0x32
	.byte	0x9f
	.byte	0
.LVUS119:
	.uleb128 .LVU533
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1061
	.uleb128 .LVU1083
	.uleb128 .LVU1083
	.uleb128 .LVU1109
	.uleb128 .LVU1109
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1294
	.uleb128 .LVU1294
	.uleb128 .LVU1316
	.uleb128 .LVU1316
	.uleb128 .LVU1331
.LLST119:
	.byte	0x6
	.quad	.LVL144
	.byte	0x4
	.uleb128 .LVL144-.LVL144
	.uleb128 .LVL155-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL144
	.uleb128 .LVL181-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL144
	.uleb128 .LVL191-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL144
	.uleb128 .LVL246-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL144
	.uleb128 .LVL249-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL144
	.uleb128 .LVL251-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL276-.LVL144
	.uleb128 .LVL281-.LVL144
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL281-.LVL144
	.uleb128 .LVL289-.LVL144
	.uleb128 0x3
	.byte	0x71
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL289-.LVL144
	.uleb128 .LVL314-.LVL144
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0x31
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL323-.LVL144
	.uleb128 .LVL335-.LVL144
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0x31
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL336-.LVL144
	.uleb128 .LVL358-.LVL144
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0x31
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL358-.LVL144
	.uleb128 .LVL366-.LVL144
	.uleb128 0x3
	.byte	0x71
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL366-.LVL144
	.uleb128 .LVL374-.LVL144
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS120:
	.uleb128 .LVU534
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1068
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1320
.LLST120:
	.byte	0x6
	.quad	.LVL144
	.byte	0x4
	.uleb128 .LVL144-.LVL144
	.uleb128 .LVL155-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL144
	.uleb128 .LVL181-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL144
	.uleb128 .LVL191-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL144
	.uleb128 .LVL246-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL144
	.uleb128 .LVL249-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL144
	.uleb128 .LVL251-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL278-.LVL144
	.uleb128 .LVL314-.LVL144
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL323-.LVL144
	.uleb128 .LVL335-.LVL144
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL336-.LVL144
	.uleb128 .LVL370-.LVL144
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS121:
	.uleb128 .LVU535
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1087
	.uleb128 .LVU1109
	.uleb128 .LVU1109
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1294
	.uleb128 .LVU1294
	.uleb128 .LVU1316
.LLST121:
	.byte	0x6
	.quad	.LVL144
	.byte	0x4
	.uleb128 .LVL144-.LVL144
	.uleb128 .LVL155-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL144
	.uleb128 .LVL181-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL144
	.uleb128 .LVL191-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL144
	.uleb128 .LVL246-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL144
	.uleb128 .LVL249-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL144
	.uleb128 .LVL251-.LVL144
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL283-.LVL144
	.uleb128 .LVL289-.LVL144
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL289-.LVL144
	.uleb128 .LVL314-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL323-.LVL144
	.uleb128 .LVL335-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL336-.LVL144
	.uleb128 .LVL358-.LVL144
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL358-.LVL144
	.uleb128 .LVL366-.LVL144
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS122:
	.uleb128 .LVU538
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1116
	.uleb128 .LVU1181
	.uleb128 .LVU1181
	.uleb128 .LVU1195
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
	.uleb128 .LVU1231
	.uleb128 .LVU1232
	.uleb128 .LVU1233
	.uleb128 .LVU1234
	.uleb128 .LVU1235
	.uleb128 .LVU1236
	.uleb128 .LVU1244
	.uleb128 .LVU1245
	.uleb128 .LVU1246
	.uleb128 .LVU1247
	.uleb128 .LVU1248
	.uleb128 .LVU1249
	.uleb128 .LVU1257
	.uleb128 .LVU1258
	.uleb128 .LVU1259
	.uleb128 .LVU1268
	.uleb128 .LVU1269
	.uleb128 .LVU1270
	.uleb128 .LVU1271
	.uleb128 .LVU1273
	.uleb128 .LVU1281
	.uleb128 .LVU1282
.LLST122:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL155-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LVL246-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL145
	.uleb128 .LVL249-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL145
	.uleb128 .LVL251-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL292-.LVL145
	.uleb128 .LVL309-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL309-.LVL145
	.uleb128 .LVL313-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL323-.LVL145
	.uleb128 .LVL324-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL325-.LVL145
	.uleb128 .LVL326-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL327-.LVL145
	.uleb128 .LVL328-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL329-.LVL145
	.uleb128 .LVL330-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL331-.LVL145
	.uleb128 .LVL332-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL333-.LVL145
	.uleb128 .LVL334-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL336-.LVL145
	.uleb128 .LVL337-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL338-.LVL145
	.uleb128 .LVL339-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL340-.LVL145
	.uleb128 .LVL341-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL342-.LVL145
	.uleb128 .LVL343-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL344-.LVL145
	.uleb128 .LVL347-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL348-.LVL145
	.uleb128 .LVL349-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL350-.LVL145
	.uleb128 .LVL351-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL352-.LVL145
	.uleb128 .LVL353-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS123:
	.uleb128 .LVU539
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1122
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1271
.LLST123:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL155-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LVL246-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL145
	.uleb128 .LVL249-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL145
	.uleb128 .LVL251-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL294-.LVL145
	.uleb128 .LVL314-.LVL145
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL323-.LVL145
	.uleb128 .LVL335-.LVL145
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL336-.LVL145
	.uleb128 .LVL350-.LVL145
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS124:
	.uleb128 .LVU540
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST124:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL157-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LFE7032-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS125:
	.uleb128 .LVU541
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1160
	.uleb128 .LVU1181
	.uleb128 .LVU1181
	.uleb128 .LVU1195
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
	.uleb128 .LVU1231
	.uleb128 .LVU1232
	.uleb128 .LVU1233
	.uleb128 .LVU1234
.LLST125:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL155-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LVL246-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL145
	.uleb128 .LVL249-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL145
	.uleb128 .LVL251-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL304-.LVL145
	.uleb128 .LVL309-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL309-.LVL145
	.uleb128 .LVL313-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL323-.LVL145
	.uleb128 .LVL324-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL325-.LVL145
	.uleb128 .LVL326-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL327-.LVL145
	.uleb128 .LVL328-.LVL145
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL329-.LVL145
	.uleb128 .LVL330-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL331-.LVL145
	.uleb128 .LVL332-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS126:
	.uleb128 .LVU542
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1166
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1233
.LLST126:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL155-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LVL246-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL145
	.uleb128 .LVL249-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL145
	.uleb128 .LVL251-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL306-.LVL145
	.uleb128 .LVL314-.LVL145
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL323-.LVL145
	.uleb128 .LVL331-.LVL145
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS127:
	.uleb128 .LVU543
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1182
	.uleb128 .LVU1195
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
.LLST127:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL155-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LVL246-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL145
	.uleb128 .LVL249-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL145
	.uleb128 .LVL251-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL309-.LVL145
	.uleb128 .LVL313-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL323-.LVL145
	.uleb128 .LVL324-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL325-.LVL145
	.uleb128 .LVL326-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL327-.LVL145
	.uleb128 .LVL328-.LVL145
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS128:
	.uleb128 .LVU544
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST128:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL157-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LFE7032-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS129:
	.uleb128 .LVU545
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1365
	.uleb128 .LVU1365
	.uleb128 .LVU1398
	.uleb128 .LVU1398
	.uleb128 .LVU1400
	.uleb128 .LVU1400
	.uleb128 .LVU1413
	.uleb128 .LVU1413
	.uleb128 .LVU1424
	.uleb128 .LVU1431
	.uleb128 0
.LLST129:
	.byte	0x6
	.quad	.LVL145
	.byte	0x4
	.uleb128 .LVL145-.LVL145
	.uleb128 .LVL155-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL145
	.uleb128 .LVL181-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL145
	.uleb128 .LVL191-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL145
	.uleb128 .LVL273-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL145
	.uleb128 .LVL387-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL387-.LVL145
	.uleb128 .LVL395-.LVL145
	.uleb128 0x6
	.byte	0xc
	.long	0x186a0
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL395-.LVL145
	.uleb128 .LVL397-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL397-.LVL145
	.uleb128 .LVL399-.LVL145
	.uleb128 0x6
	.byte	0xc
	.long	0x186a0
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL399-.LVL145
	.uleb128 .LVL404-.LVL145
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL405-.LVL145
	.uleb128 .LFE7032-.LVL145
	.uleb128 0x6
	.byte	0xc
	.long	0x186a0
	.byte	0x9f
	.byte	0
.LVUS130:
	.uleb128 .LVU548
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST130:
	.byte	0x6
	.quad	.LVL146
	.byte	0x4
	.uleb128 .LVL146-.LVL146
	.uleb128 .LVL157-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL146
	.uleb128 .LVL181-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL146
	.uleb128 .LVL191-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL146
	.uleb128 .LFE7032-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS131:
	.uleb128 .LVU549
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST131:
	.byte	0x6
	.quad	.LVL146
	.byte	0x4
	.uleb128 .LVL146-.LVL146
	.uleb128 .LVL157-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL146
	.uleb128 .LVL181-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL146
	.uleb128 .LVL191-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL146
	.uleb128 .LFE7032-.LVL146
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS132:
	.uleb128 .LVU552
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1522
	.uleb128 .LVU1522
	.uleb128 .LVU1523
	.uleb128 .LVU1523
	.uleb128 0
.LLST132:
	.byte	0x6
	.quad	.LVL147
	.byte	0x4
	.uleb128 .LVL147-.LVL147
	.uleb128 .LVL155-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL147
	.uleb128 .LVL181-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL147
	.uleb128 .LVL191-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL147
	.uleb128 .LVL273-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL147
	.uleb128 .LVL419-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL419-.LVL147
	.uleb128 .LVL420-1-.LVL147
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL420-1-.LVL147
	.uleb128 .LFE7032-.LVL147
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183152
	.byte	0
.LVUS133:
	.uleb128 .LVU553
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1565
	.uleb128 .LVU1807
	.uleb128 .LVU1835
	.uleb128 .LVU2003
	.uleb128 .LVU2141
	.uleb128 .LVU2150
.LLST133:
	.byte	0x6
	.quad	.LVL147
	.byte	0x4
	.uleb128 .LVL147-.LVL147
	.uleb128 .LVL155-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL147
	.uleb128 .LVL181-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL147
	.uleb128 .LVL191-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL147
	.uleb128 .LVL273-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL147
	.uleb128 .LVL423-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL147
	.uleb128 .LVL428-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL430-.LVL147
	.uleb128 .LVL493-.LVL147
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL505-.LVL147
	.uleb128 .LVL580-.LVL147
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL613-.LVL147
	.uleb128 .LVL614-.LVL147
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS134:
	.uleb128 .LVU554
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
.LLST134:
	.byte	0x6
	.quad	.LVL147
	.byte	0x4
	.uleb128 .LVL147-.LVL147
	.uleb128 .LVL155-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL147
	.uleb128 .LVL181-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL147
	.uleb128 .LVL191-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL147
	.uleb128 .LVL273-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL147
	.uleb128 .LVL423-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL147
	.uleb128 .LVL428-.LVL147
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS135:
	.uleb128 .LVU557
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1599
	.uleb128 .LVU1807
	.uleb128 .LVU1835
	.uleb128 .LVU1994
.LLST135:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL155-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LVL273-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL148
	.uleb128 .LVL423-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL148
	.uleb128 .LVL428-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL438-.LVL148
	.uleb128 .LVL493-.LVL148
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL505-.LVL148
	.uleb128 .LVL579-.LVL148
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS136:
	.uleb128 .LVU558
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1615
	.uleb128 .LVU1616
	.uleb128 .LVU1616
	.uleb128 .LVU1761
	.uleb128 .LVU1767
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1830
	.uleb128 .LVU1831
	.uleb128 .LVU1832
	.uleb128 .LVU1833
	.uleb128 .LVU1834
	.uleb128 .LVU1835
	.uleb128 .LVU1836
	.uleb128 .LVU1837
	.uleb128 .LVU1838
	.uleb128 .LVU1839
	.uleb128 .LVU1840
	.uleb128 .LVU1847
	.uleb128 .LVU1848
	.uleb128 .LVU1849
	.uleb128 .LVU1850
	.uleb128 .LVU1857
	.uleb128 .LVU1859
	.uleb128 .LVU1860
	.uleb128 .LVU1862
	.uleb128 .LVU1869
	.uleb128 .LVU1871
	.uleb128 .LVU1872
	.uleb128 .LVU1873
	.uleb128 .LVU1874
	.uleb128 .LVU1875
	.uleb128 .LVU1882
	.uleb128 .LVU1883
	.uleb128 .LVU1884
	.uleb128 .LVU1885
	.uleb128 .LVU1892
	.uleb128 .LVU1893
	.uleb128 .LVU1894
	.uleb128 .LVU1895
	.uleb128 .LVU1902
	.uleb128 .LVU1903
	.uleb128 .LVU1904
	.uleb128 .LVU1913
	.uleb128 .LVU1914
	.uleb128 .LVU1915
	.uleb128 .LVU1916
	.uleb128 .LVU1918
	.uleb128 .LVU1925
	.uleb128 .LVU1926
	.uleb128 .LVU1927
	.uleb128 .LVU1928
	.uleb128 .LVU1935
	.uleb128 .LVU1936
	.uleb128 .LVU1943
	.uleb128 .LVU1944
	.uleb128 .LVU1945
	.uleb128 .LVU1946
	.uleb128 .LVU1947
	.uleb128 .LVU1948
	.uleb128 .LVU1949
	.uleb128 .LVU1950
	.uleb128 .LVU1951
	.uleb128 .LVU1952
	.uleb128 .LVU1959
	.uleb128 .LVU1960
	.uleb128 .LVU1961
	.uleb128 .LVU1962
	.uleb128 .LVU1963
	.uleb128 .LVU1964
	.uleb128 .LVU1971
	.uleb128 .LVU1972
	.uleb128 .LVU1973
	.uleb128 .LVU1974
	.uleb128 .LVU1981
	.uleb128 .LVU1982
	.uleb128 .LVU1983
	.uleb128 .LVU1984
	.uleb128 .LVU1991
	.uleb128 .LVU1992
.LLST136:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL155-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LVL273-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL148
	.uleb128 .LVL423-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL148
	.uleb128 .LVL428-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL441-.LVL148
	.uleb128 .LVL442-1-.LVL148
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL442-1-.LVL148
	.uleb128 .LVL482-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL483-.LVL148
	.uleb128 .LVL498-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL499-.LVL148
	.uleb128 .LVL500-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL501-.LVL148
	.uleb128 .LVL502-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL503-.LVL148
	.uleb128 .LVL504-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL505-.LVL148
	.uleb128 .LVL506-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL507-.LVL148
	.uleb128 .LVL508-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL509-.LVL148
	.uleb128 .LVL510-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL511-.LVL148
	.uleb128 .LVL512-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL513-.LVL148
	.uleb128 .LVL514-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL515-.LVL148
	.uleb128 .LVL517-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL518-.LVL148
	.uleb128 .LVL520-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL521-.LVL148
	.uleb128 .LVL523-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL524-.LVL148
	.uleb128 .LVL525-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL526-.LVL148
	.uleb128 .LVL527-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL528-.LVL148
	.uleb128 .LVL529-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL530-.LVL148
	.uleb128 .LVL531-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL532-.LVL148
	.uleb128 .LVL533-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL534-.LVL148
	.uleb128 .LVL535-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL536-.LVL148
	.uleb128 .LVL537-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL538-.LVL148
	.uleb128 .LVL541-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL542-.LVL148
	.uleb128 .LVL543-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL544-.LVL148
	.uleb128 .LVL545-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL546-.LVL148
	.uleb128 .LVL547-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL548-.LVL148
	.uleb128 .LVL549-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL550-.LVL148
	.uleb128 .LVL551-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL552-.LVL148
	.uleb128 .LVL553-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL554-.LVL148
	.uleb128 .LVL555-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL556-.LVL148
	.uleb128 .LVL557-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL558-.LVL148
	.uleb128 .LVL559-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL560-.LVL148
	.uleb128 .LVL561-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL562-.LVL148
	.uleb128 .LVL563-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL564-.LVL148
	.uleb128 .LVL565-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL566-.LVL148
	.uleb128 .LVL567-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL568-.LVL148
	.uleb128 .LVL569-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL570-.LVL148
	.uleb128 .LVL571-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL572-.LVL148
	.uleb128 .LVL573-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL574-.LVL148
	.uleb128 .LVL575-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL576-.LVL148
	.uleb128 .LVL577-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS137:
	.uleb128 .LVU559
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1628
	.uleb128 .LVU1761
	.uleb128 .LVU1767
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1830
	.uleb128 .LVU1831
	.uleb128 .LVU1832
	.uleb128 .LVU1833
	.uleb128 .LVU1834
	.uleb128 .LVU1835
	.uleb128 .LVU1836
	.uleb128 .LVU1837
	.uleb128 .LVU1838
	.uleb128 .LVU1839
	.uleb128 .LVU1840
	.uleb128 .LVU1847
	.uleb128 .LVU1848
	.uleb128 .LVU1849
	.uleb128 .LVU1850
	.uleb128 .LVU1857
	.uleb128 .LVU1859
	.uleb128 .LVU1860
	.uleb128 .LVU1862
	.uleb128 .LVU1869
	.uleb128 .LVU1871
	.uleb128 .LVU1872
	.uleb128 .LVU1873
	.uleb128 .LVU1874
	.uleb128 .LVU1875
	.uleb128 .LVU1882
	.uleb128 .LVU1883
	.uleb128 .LVU1884
	.uleb128 .LVU1885
	.uleb128 .LVU1892
	.uleb128 .LVU1893
	.uleb128 .LVU1894
	.uleb128 .LVU1895
	.uleb128 .LVU1902
	.uleb128 .LVU1903
	.uleb128 .LVU1904
	.uleb128 .LVU1913
	.uleb128 .LVU1914
	.uleb128 .LVU1915
	.uleb128 .LVU1916
	.uleb128 .LVU1918
	.uleb128 .LVU1925
	.uleb128 .LVU1926
	.uleb128 .LVU1927
	.uleb128 .LVU1928
	.uleb128 .LVU1935
	.uleb128 .LVU1936
	.uleb128 .LVU1943
	.uleb128 .LVU1944
	.uleb128 .LVU1945
	.uleb128 .LVU1946
	.uleb128 .LVU1947
	.uleb128 .LVU1948
	.uleb128 .LVU1949
	.uleb128 .LVU1950
	.uleb128 .LVU1951
	.uleb128 .LVU1952
	.uleb128 .LVU1959
	.uleb128 .LVU1960
	.uleb128 .LVU1961
	.uleb128 .LVU1962
	.uleb128 .LVU1963
	.uleb128 .LVU1964
	.uleb128 .LVU1971
	.uleb128 .LVU1972
.LLST137:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL155-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LVL273-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL148
	.uleb128 .LVL423-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL148
	.uleb128 .LVL428-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL446-.LVL148
	.uleb128 .LVL482-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL483-.LVL148
	.uleb128 .LVL498-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL499-.LVL148
	.uleb128 .LVL500-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL501-.LVL148
	.uleb128 .LVL502-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL503-.LVL148
	.uleb128 .LVL504-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL505-.LVL148
	.uleb128 .LVL506-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL507-.LVL148
	.uleb128 .LVL508-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL509-.LVL148
	.uleb128 .LVL510-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL511-.LVL148
	.uleb128 .LVL512-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL513-.LVL148
	.uleb128 .LVL514-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL515-.LVL148
	.uleb128 .LVL517-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL518-.LVL148
	.uleb128 .LVL520-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL521-.LVL148
	.uleb128 .LVL523-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL524-.LVL148
	.uleb128 .LVL525-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL526-.LVL148
	.uleb128 .LVL527-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL528-.LVL148
	.uleb128 .LVL529-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL530-.LVL148
	.uleb128 .LVL531-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL532-.LVL148
	.uleb128 .LVL533-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL534-.LVL148
	.uleb128 .LVL535-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL536-.LVL148
	.uleb128 .LVL537-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL538-.LVL148
	.uleb128 .LVL541-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL542-.LVL148
	.uleb128 .LVL543-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL544-.LVL148
	.uleb128 .LVL545-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL546-.LVL148
	.uleb128 .LVL547-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL548-.LVL148
	.uleb128 .LVL549-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL550-.LVL148
	.uleb128 .LVL551-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL552-.LVL148
	.uleb128 .LVL553-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL554-.LVL148
	.uleb128 .LVL555-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL556-.LVL148
	.uleb128 .LVL557-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL558-.LVL148
	.uleb128 .LVL559-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL560-.LVL148
	.uleb128 .LVL561-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL562-.LVL148
	.uleb128 .LVL563-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL564-.LVL148
	.uleb128 .LVL565-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL566-.LVL148
	.uleb128 .LVL567-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL568-.LVL148
	.uleb128 .LVL569-.LVL148
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS138:
	.uleb128 .LVU560
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1634
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1963
.LLST138:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL155-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LVL273-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL148
	.uleb128 .LVL423-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL148
	.uleb128 .LVL428-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL448-.LVL148
	.uleb128 .LVL498-.LVL148
	.uleb128 0x2
	.byte	0x33
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL499-.LVL148
	.uleb128 .LVL566-.LVL148
	.uleb128 0x2
	.byte	0x33
	.byte	0x9f
	.byte	0
.LVUS139:
	.uleb128 .LVU561
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1652
	.uleb128 .LVU1687
	.uleb128 .LVU1687
	.uleb128 .LVU1761
	.uleb128 .LVU1767
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1830
	.uleb128 .LVU1831
	.uleb128 .LVU1832
	.uleb128 .LVU1833
	.uleb128 .LVU1834
	.uleb128 .LVU1835
	.uleb128 .LVU1836
	.uleb128 .LVU1837
	.uleb128 .LVU1838
	.uleb128 .LVU1839
	.uleb128 .LVU1840
	.uleb128 .LVU1847
	.uleb128 .LVU1848
	.uleb128 .LVU1849
	.uleb128 .LVU1850
	.uleb128 .LVU1857
	.uleb128 .LVU1859
	.uleb128 .LVU1860
	.uleb128 .LVU1862
	.uleb128 .LVU1869
	.uleb128 .LVU1871
	.uleb128 .LVU1872
	.uleb128 .LVU1873
	.uleb128 .LVU1874
	.uleb128 .LVU1875
	.uleb128 .LVU1882
	.uleb128 .LVU1883
	.uleb128 .LVU1884
	.uleb128 .LVU1885
	.uleb128 .LVU1892
	.uleb128 .LVU1893
	.uleb128 .LVU1894
	.uleb128 .LVU1895
	.uleb128 .LVU1902
	.uleb128 .LVU1903
	.uleb128 .LVU1904
	.uleb128 .LVU1913
	.uleb128 .LVU1914
	.uleb128 .LVU1915
	.uleb128 .LVU1916
	.uleb128 .LVU1918
	.uleb128 .LVU1925
	.uleb128 .LVU1926
	.uleb128 .LVU1927
	.uleb128 .LVU1928
	.uleb128 .LVU1935
	.uleb128 .LVU1943
	.uleb128 .LVU1943
	.uleb128 .LVU1944
	.uleb128 .LVU1945
	.uleb128 .LVU1961
.LLST139:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL155-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LVL273-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL148
	.uleb128 .LVL423-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL148
	.uleb128 .LVL428-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL451-.LVL148
	.uleb128 .LVL459-.LVL148
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL459-.LVL148
	.uleb128 .LVL482-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL483-.LVL148
	.uleb128 .LVL498-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL499-.LVL148
	.uleb128 .LVL500-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL501-.LVL148
	.uleb128 .LVL502-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL503-.LVL148
	.uleb128 .LVL504-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL505-.LVL148
	.uleb128 .LVL506-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL507-.LVL148
	.uleb128 .LVL508-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL509-.LVL148
	.uleb128 .LVL510-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL511-.LVL148
	.uleb128 .LVL512-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL513-.LVL148
	.uleb128 .LVL514-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL515-.LVL148
	.uleb128 .LVL517-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL518-.LVL148
	.uleb128 .LVL520-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL521-.LVL148
	.uleb128 .LVL523-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL524-.LVL148
	.uleb128 .LVL525-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL526-.LVL148
	.uleb128 .LVL527-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL528-.LVL148
	.uleb128 .LVL529-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL530-.LVL148
	.uleb128 .LVL531-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL532-.LVL148
	.uleb128 .LVL533-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL534-.LVL148
	.uleb128 .LVL535-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL536-.LVL148
	.uleb128 .LVL537-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL538-.LVL148
	.uleb128 .LVL541-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL542-.LVL148
	.uleb128 .LVL543-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL544-.LVL148
	.uleb128 .LVL545-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL546-.LVL148
	.uleb128 .LVL547-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL548-.LVL148
	.uleb128 .LVL549-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL550-.LVL148
	.uleb128 .LVL552-.LVL148
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL552-.LVL148
	.uleb128 .LVL553-.LVL148
	.uleb128 0x9
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL554-.LVL148
	.uleb128 .LVL564-.LVL148
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS140:
	.uleb128 .LVU562
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST140:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL157-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LFE7032-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS141:
	.uleb128 .LVU563
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1665
	.uleb128 .LVU1687
	.uleb128 .LVU1687
	.uleb128 .LVU1761
	.uleb128 .LVU1767
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1830
	.uleb128 .LVU1831
	.uleb128 .LVU1832
	.uleb128 .LVU1833
	.uleb128 .LVU1834
	.uleb128 .LVU1835
	.uleb128 .LVU1836
	.uleb128 .LVU1837
	.uleb128 .LVU1838
	.uleb128 .LVU1839
	.uleb128 .LVU1840
	.uleb128 .LVU1847
	.uleb128 .LVU1848
	.uleb128 .LVU1849
	.uleb128 .LVU1850
	.uleb128 .LVU1857
	.uleb128 .LVU1859
	.uleb128 .LVU1860
	.uleb128 .LVU1862
	.uleb128 .LVU1869
	.uleb128 .LVU1871
	.uleb128 .LVU1872
	.uleb128 .LVU1873
	.uleb128 .LVU1874
	.uleb128 .LVU1875
	.uleb128 .LVU1882
	.uleb128 .LVU1883
	.uleb128 .LVU1884
	.uleb128 .LVU1885
	.uleb128 .LVU1892
	.uleb128 .LVU1893
	.uleb128 .LVU1894
	.uleb128 .LVU1895
	.uleb128 .LVU1902
	.uleb128 .LVU1903
	.uleb128 .LVU1904
	.uleb128 .LVU1913
	.uleb128 .LVU1914
	.uleb128 .LVU1915
	.uleb128 .LVU1916
	.uleb128 .LVU1918
	.uleb128 .LVU1925
	.uleb128 .LVU1926
	.uleb128 .LVU1927
	.uleb128 .LVU1928
	.uleb128 .LVU1935
	.uleb128 .LVU1943
	.uleb128 .LVU1943
	.uleb128 .LVU1944
	.uleb128 .LVU1945
	.uleb128 .LVU1947
.LLST141:
	.byte	0x6
	.quad	.LVL148
	.byte	0x4
	.uleb128 .LVL148-.LVL148
	.uleb128 .LVL155-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL148
	.uleb128 .LVL181-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL148
	.uleb128 .LVL191-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL148
	.uleb128 .LVL273-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL148
	.uleb128 .LVL423-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL148
	.uleb128 .LVL428-.LVL148
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL454-.LVL148
	.uleb128 .LVL459-.LVL148
	.uleb128 0x5
	.byte	0x71
	.sleb128 0
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL459-.LVL148
	.uleb128 .LVL482-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL483-.LVL148
	.uleb128 .LVL498-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL499-.LVL148
	.uleb128 .LVL500-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL501-.LVL148
	.uleb128 .LVL502-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL503-.LVL148
	.uleb128 .LVL504-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL505-.LVL148
	.uleb128 .LVL506-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL507-.LVL148
	.uleb128 .LVL508-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL509-.LVL148
	.uleb128 .LVL510-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL511-.LVL148
	.uleb128 .LVL512-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL513-.LVL148
	.uleb128 .LVL514-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL515-.LVL148
	.uleb128 .LVL517-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL518-.LVL148
	.uleb128 .LVL520-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL521-.LVL148
	.uleb128 .LVL523-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL524-.LVL148
	.uleb128 .LVL525-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL526-.LVL148
	.uleb128 .LVL527-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL528-.LVL148
	.uleb128 .LVL529-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL530-.LVL148
	.uleb128 .LVL531-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL532-.LVL148
	.uleb128 .LVL533-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL534-.LVL148
	.uleb128 .LVL535-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL536-.LVL148
	.uleb128 .LVL537-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL538-.LVL148
	.uleb128 .LVL541-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL542-.LVL148
	.uleb128 .LVL543-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL544-.LVL148
	.uleb128 .LVL545-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL546-.LVL148
	.uleb128 .LVL547-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL548-.LVL148
	.uleb128 .LVL549-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL550-.LVL148
	.uleb128 .LVL552-.LVL148
	.uleb128 0x5
	.byte	0x71
	.sleb128 0
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL552-.LVL148
	.uleb128 .LVL553-.LVL148
	.uleb128 0xb
	.byte	0x7c
	.sleb128 0
	.byte	0x33
	.byte	0x14
	.byte	0x14
	.byte	0x1b
	.byte	0x1e
	.byte	0x1c
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL554-.LVL148
	.uleb128 .LVL556-.LVL148
	.uleb128 0x5
	.byte	0x71
	.sleb128 0
	.byte	0x30
	.byte	0x29
	.byte	0x9f
	.byte	0
.LVUS142:
	.uleb128 .LVU566
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1755
	.uleb128 .LVU1757
	.uleb128 .LVU1757
	.uleb128 .LVU1760
	.uleb128 .LVU1767
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1858
	.uleb128 .LVU1860
	.uleb128 .LVU1861
	.uleb128 .LVU1869
	.uleb128 .LVU1870
.LLST142:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL478-.LVL149
	.uleb128 .LVL480-.LVL149
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL480-.LVL149
	.uleb128 .LVL481-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL483-.LVL149
	.uleb128 .LVL485-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL515-.LVL149
	.uleb128 .LVL516-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL518-.LVL149
	.uleb128 .LVL519-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL521-.LVL149
	.uleb128 .LVL522-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS143:
	.uleb128 .LVU567
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1700
	.uleb128 .LVU1761
	.uleb128 .LVU1767
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1859
	.uleb128 .LVU1860
	.uleb128 .LVU1862
	.uleb128 .LVU1869
	.uleb128 .LVU1871
	.uleb128 .LVU1872
	.uleb128 .LVU1873
	.uleb128 .LVU1874
	.uleb128 .LVU1875
	.uleb128 .LVU1882
	.uleb128 .LVU1883
	.uleb128 .LVU1884
	.uleb128 .LVU1885
	.uleb128 .LVU1892
	.uleb128 .LVU1893
	.uleb128 .LVU1894
	.uleb128 .LVU1895
	.uleb128 .LVU1902
	.uleb128 .LVU1903
	.uleb128 .LVU1904
	.uleb128 .LVU1913
	.uleb128 .LVU1914
	.uleb128 .LVU1915
.LLST143:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL464-.LVL149
	.uleb128 .LVL482-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL483-.LVL149
	.uleb128 .LVL485-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL515-.LVL149
	.uleb128 .LVL517-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL518-.LVL149
	.uleb128 .LVL520-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL521-.LVL149
	.uleb128 .LVL523-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL524-.LVL149
	.uleb128 .LVL525-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL526-.LVL149
	.uleb128 .LVL527-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL528-.LVL149
	.uleb128 .LVL529-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL530-.LVL149
	.uleb128 .LVL531-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL532-.LVL149
	.uleb128 .LVL533-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL534-.LVL149
	.uleb128 .LVL535-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL536-.LVL149
	.uleb128 .LVL537-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL538-.LVL149
	.uleb128 .LVL541-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL542-.LVL149
	.uleb128 .LVL543-.LVL149
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS144:
	.uleb128 .LVU568
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST144:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL157-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS145:
	.uleb128 .LVU569
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1755
	.uleb128 .LVU1757
	.uleb128 .LVU1757
	.uleb128 .LVU1760
	.uleb128 .LVU1767
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1858
	.uleb128 .LVU1860
	.uleb128 .LVU1861
	.uleb128 .LVU1869
	.uleb128 .LVU1870
.LLST145:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL478-.LVL149
	.uleb128 .LVL480-.LVL149
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL480-.LVL149
	.uleb128 .LVL481-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL483-.LVL149
	.uleb128 .LVL485-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL515-.LVL149
	.uleb128 .LVL516-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL518-.LVL149
	.uleb128 .LVL519-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL521-.LVL149
	.uleb128 .LVL522-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS146:
	.uleb128 .LVU570
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1740
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1874
.LLST146:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL475-.LVL149
	.uleb128 .LVL485-.LVL149
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL515-.LVL149
	.uleb128 .LVL526-.LVL149
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS147:
	.uleb128 .LVU571
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1769
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1858
	.uleb128 .LVU1860
	.uleb128 .LVU1861
	.uleb128 .LVU1869
	.uleb128 .LVU1870
.LLST147:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL483-.LVL149
	.uleb128 .LVL485-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL515-.LVL149
	.uleb128 .LVL516-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL518-.LVL149
	.uleb128 .LVL519-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL521-.LVL149
	.uleb128 .LVL522-.LVL149
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS148:
	.uleb128 .LVU572
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1791
	.uleb128 .LVU1807
	.uleb128 .LVU1835
	.uleb128 .LVU1839
.LLST148:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL489-.LVL149
	.uleb128 .LVL493-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL505-.LVL149
	.uleb128 .LVL509-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS149:
	.uleb128 .LVU573
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1797
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1837
.LLST149:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL491-.LVL149
	.uleb128 .LVL498-.LVL149
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL499-.LVL149
	.uleb128 .LVL507-.LVL149
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS150:
	.uleb128 .LVU574
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1816
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1835
.LLST150:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL149
	.uleb128 .LVL428-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL494-.LVL149
	.uleb128 .LVL498-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL499-.LVL149
	.uleb128 .LVL505-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS151:
	.uleb128 .LVU575
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST151:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL157-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS152:
	.uleb128 .LVU576
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST152:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL157-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS153:
	.uleb128 .LVU577
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2033
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2363
	.uleb128 0
.LLST153:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL149
	.uleb128 .LVL586-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL613-.LVL149
	.uleb128 .LVL614-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL670-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS154:
	.uleb128 .LVU578
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2057
	.uleb128 .LVU2141
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2150
	.uleb128 .LVU2180
	.uleb128 .LVU2208
	.uleb128 .LVU2312
	.uleb128 .LVU2320
	.uleb128 .LVU2356
	.uleb128 .LVU2356
	.uleb128 0
.LLST154:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL149
	.uleb128 .LVL589-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL591-.LVL149
	.uleb128 .LVL613-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL613-.LVL149
	.uleb128 .LVL614-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL149
	.uleb128 .LVL621-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL633-.LVL149
	.uleb128 .LVL660-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL661-.LVL149
	.uleb128 .LVL669-.LVL149
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL669-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS155:
	.uleb128 .LVU579
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2356
	.uleb128 0
.LLST155:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL149
	.uleb128 .LVL589-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL613-.LVL149
	.uleb128 .LVL614-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL669-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS156:
	.uleb128 .LVU580
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2129
	.uleb128 .LVU2131
	.uleb128 .LVU2131
	.uleb128 .LVU2134
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2150
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2203
	.uleb128 .LVU2204
	.uleb128 .LVU2205
	.uleb128 .LVU2206
	.uleb128 .LVU2207
	.uleb128 .LVU2208
	.uleb128 .LVU2209
	.uleb128 .LVU2210
	.uleb128 .LVU2211
	.uleb128 .LVU2212
	.uleb128 .LVU2213
	.uleb128 .LVU2214
	.uleb128 .LVU2215
	.uleb128 .LVU2223
	.uleb128 .LVU2224
	.uleb128 .LVU2356
	.uleb128 0
.LLST156:
	.byte	0x6
	.quad	.LVL149
	.byte	0x4
	.uleb128 .LVL149-.LVL149
	.uleb128 .LVL155-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL149
	.uleb128 .LVL181-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL149
	.uleb128 .LVL191-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL149
	.uleb128 .LVL273-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL149
	.uleb128 .LVL423-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL149
	.uleb128 .LVL589-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL608-.LVL149
	.uleb128 .LVL610-.LVL149
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL610-.LVL149
	.uleb128 .LVL611-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL613-.LVL149
	.uleb128 .LVL614-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL149
	.uleb128 .LVL626-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL627-.LVL149
	.uleb128 .LVL628-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL629-.LVL149
	.uleb128 .LVL630-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL631-.LVL149
	.uleb128 .LVL632-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL633-.LVL149
	.uleb128 .LVL634-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL635-.LVL149
	.uleb128 .LVL636-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL637-.LVL149
	.uleb128 .LVL638-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL639-.LVL149
	.uleb128 .LVL640-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL641-.LVL149
	.uleb128 .LVL642-.LVL149
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL669-.LVL149
	.uleb128 .LFE7032-.LVL149
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS157:
	.uleb128 .LVU583
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2097
	.uleb128 .LVU2141
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2150
	.uleb128 .LVU2180
	.uleb128 .LVU2208
	.uleb128 .LVU2225
	.uleb128 .LVU2226
	.uleb128 .LVU2228
	.uleb128 .LVU2356
	.uleb128 0
.LLST157:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL273-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL589-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL602-.LVL150
	.uleb128 .LVL613-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL613-.LVL150
	.uleb128 .LVL614-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL150
	.uleb128 .LVL621-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL633-.LVL150
	.uleb128 .LVL643-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL644-.LVL150
	.uleb128 .LVL646-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL669-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS158:
	.uleb128 .LVU584
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2111
	.uleb128 .LVU2114
	.uleb128 .LVU2114
	.uleb128 .LVU2141
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2150
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2225
	.uleb128 .LVU2226
	.uleb128 .LVU2227
	.uleb128 .LVU2356
	.uleb128 0
.LLST158:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL273-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL589-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL604-.LVL150
	.uleb128 .LVL605-1-.LVL150
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL605-1-.LVL150
	.uleb128 .LVL613-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x4
	.uleb128 .LVL613-.LVL150
	.uleb128 .LVL614-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL150
	.uleb128 .LVL626-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x4
	.uleb128 .LVL627-.LVL150
	.uleb128 .LVL643-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x4
	.uleb128 .LVL644-.LVL150
	.uleb128 .LVL645-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x4
	.uleb128 .LVL669-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS159:
	.uleb128 .LVU585
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2151
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2203
	.uleb128 .LVU2204
	.uleb128 .LVU2205
	.uleb128 .LVU2206
	.uleb128 .LVU2207
	.uleb128 .LVU2208
	.uleb128 .LVU2209
	.uleb128 .LVU2210
	.uleb128 .LVU2211
	.uleb128 .LVU2212
	.uleb128 .LVU2213
	.uleb128 .LVU2214
	.uleb128 .LVU2215
	.uleb128 .LVU2223
	.uleb128 .LVU2224
	.uleb128 .LVU2356
	.uleb128 0
.LLST159:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL273-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL589-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL613-.LVL150
	.uleb128 .LVL614-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL150
	.uleb128 .LVL626-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL627-.LVL150
	.uleb128 .LVL628-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL629-.LVL150
	.uleb128 .LVL630-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL631-.LVL150
	.uleb128 .LVL632-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL633-.LVL150
	.uleb128 .LVL634-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL635-.LVL150
	.uleb128 .LVL636-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL637-.LVL150
	.uleb128 .LVL638-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL639-.LVL150
	.uleb128 .LVL640-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL641-.LVL150
	.uleb128 .LVL642-.LVL150
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL669-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS160:
	.uleb128 .LVU586
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2164
	.uleb128 .LVU2180
	.uleb128 .LVU2208
	.uleb128 .LVU2212
	.uleb128 .LVU2356
	.uleb128 0
.LLST160:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL273-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL589-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL613-.LVL150
	.uleb128 .LVL614-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL617-.LVL150
	.uleb128 .LVL621-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL633-.LVL150
	.uleb128 .LVL637-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL669-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS161:
	.uleb128 .LVU587
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2170
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2210
	.uleb128 .LVU2356
	.uleb128 0
.LLST161:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL273-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL589-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL613-.LVL150
	.uleb128 .LVL614-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL619-.LVL150
	.uleb128 .LVL626-.LVL150
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL627-.LVL150
	.uleb128 .LVL635-.LVL150
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL669-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS162:
	.uleb128 .LVU588
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2189
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2208
	.uleb128 .LVU2356
	.uleb128 0
.LLST162:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL273-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL589-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL613-.LVL150
	.uleb128 .LVL614-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL622-.LVL150
	.uleb128 .LVL626-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL627-.LVL150
	.uleb128 .LVL633-.LVL150
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL669-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS163:
	.uleb128 .LVU589
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2256
	.uleb128 .LVU2268
	.uleb128 .LVU2276
	.uleb128 .LVU2305
	.uleb128 .LVU2320
	.uleb128 .LVU2355
	.uleb128 0
.LLST163:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL650-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL652-.LVL150
	.uleb128 .LVL653-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL659-.LVL150
	.uleb128 .LVL661-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL668-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS164:
	.uleb128 .LVU590
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST164:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL157-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS165:
	.uleb128 .LVU591
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2293
	.uleb128 .LVU2305
	.uleb128 .LVU2320
	.uleb128 .LVU2348
	.uleb128 0
.LLST165:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL155-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LVL423-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL150
	.uleb128 .LVL657-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL659-.LVL150
	.uleb128 .LVL661-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL667-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS166:
	.uleb128 .LVU592
	.uleb128 .LVU627
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 0
.LLST166:
	.byte	0x6
	.quad	.LVL150
	.byte	0x4
	.uleb128 .LVL150-.LVL150
	.uleb128 .LVL157-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL150
	.uleb128 .LVL181-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL150
	.uleb128 .LVL191-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL150
	.uleb128 .LFE7032-.LVL150
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS167:
	.uleb128 .LVU597
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU969
	.uleb128 .LVU1050
	.uleb128 .LVU1057
	.uleb128 .LVU1058
	.uleb128 .LVU1059
	.uleb128 .LVU1181
	.uleb128 .LVU1181
	.uleb128 .LVU1189
	.uleb128 .LVU1189
	.uleb128 .LVU1195
	.uleb128 .LVU1203
	.uleb128 .LVU1204
	.uleb128 .LVU1212
	.uleb128 .LVU1213
	.uleb128 .LVU1221
	.uleb128 .LVU1222
	.uleb128 .LVU1223
	.uleb128 .LVU1224
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
	.uleb128 .LVU1231
	.uleb128 .LVU1232
	.uleb128 .LVU1233
	.uleb128 .LVU1234
	.uleb128 .LVU1235
	.uleb128 .LVU1236
	.uleb128 .LVU1244
	.uleb128 .LVU1245
	.uleb128 .LVU1246
	.uleb128 .LVU1247
	.uleb128 .LVU1248
	.uleb128 .LVU1249
	.uleb128 .LVU1257
	.uleb128 .LVU1258
	.uleb128 .LVU1259
	.uleb128 .LVU1268
	.uleb128 .LVU1269
	.uleb128 .LVU1270
	.uleb128 .LVU1271
	.uleb128 .LVU1273
	.uleb128 .LVU1281
	.uleb128 .LVU1282
	.uleb128 .LVU1283
	.uleb128 .LVU1284
	.uleb128 .LVU1292
	.uleb128 .LVU1293
	.uleb128 .LVU1294
	.uleb128 .LVU1295
	.uleb128 .LVU1303
	.uleb128 .LVU1304
	.uleb128 .LVU1305
	.uleb128 .LVU1306
	.uleb128 .LVU1314
	.uleb128 .LVU1315
	.uleb128 .LVU1316
	.uleb128 .LVU1317
	.uleb128 .LVU1318
	.uleb128 .LVU1319
	.uleb128 .LVU1320
	.uleb128 .LVU1321
	.uleb128 .LVU1329
	.uleb128 .LVU1330
	.uleb128 .LVU1331
	.uleb128 .LVU1332
	.uleb128 .LVU1333
	.uleb128 .LVU1334
	.uleb128 .LVU1342
	.uleb128 .LVU1343
	.uleb128 .LVU1344
	.uleb128 .LVU1345
	.uleb128 .LVU1346
	.uleb128 .LVU1347
	.uleb128 .LVU1398
	.uleb128 .LVU1399
	.uleb128 .LVU1420
	.uleb128 .LVU1421
	.uleb128 .LVU1422
	.uleb128 .LVU1423
.LLST167:
	.byte	0x6
	.quad	.LVL151
	.byte	0x4
	.uleb128 .LVL151-.LVL151
	.uleb128 .LVL155-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL151
	.uleb128 .LVL181-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL151
	.uleb128 .LVL191-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL151
	.uleb128 .LVL246-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL151
	.uleb128 .LVL249-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL151
	.uleb128 .LVL251-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL251-.LVL151
	.uleb128 .LVL271-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL274-.LVL151
	.uleb128 .LVL275-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL276-.LVL151
	.uleb128 .LVL309-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL309-.LVL151
	.uleb128 .LVL311-.LVL151
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL311-.LVL151
	.uleb128 .LVL313-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL314-.LVL151
	.uleb128 .LVL315-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL317-.LVL151
	.uleb128 .LVL318-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL319-.LVL151
	.uleb128 .LVL320-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL321-.LVL151
	.uleb128 .LVL322-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL323-.LVL151
	.uleb128 .LVL324-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL325-.LVL151
	.uleb128 .LVL326-.LVL151
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL327-.LVL151
	.uleb128 .LVL328-.LVL151
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL329-.LVL151
	.uleb128 .LVL330-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL331-.LVL151
	.uleb128 .LVL332-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL333-.LVL151
	.uleb128 .LVL334-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL336-.LVL151
	.uleb128 .LVL337-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL338-.LVL151
	.uleb128 .LVL339-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL340-.LVL151
	.uleb128 .LVL341-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL342-.LVL151
	.uleb128 .LVL343-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL344-.LVL151
	.uleb128 .LVL347-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL348-.LVL151
	.uleb128 .LVL349-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL350-.LVL151
	.uleb128 .LVL351-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL352-.LVL151
	.uleb128 .LVL353-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL354-.LVL151
	.uleb128 .LVL355-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL356-.LVL151
	.uleb128 .LVL357-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL358-.LVL151
	.uleb128 .LVL359-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL360-.LVL151
	.uleb128 .LVL361-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL362-.LVL151
	.uleb128 .LVL363-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL364-.LVL151
	.uleb128 .LVL365-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL366-.LVL151
	.uleb128 .LVL367-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL368-.LVL151
	.uleb128 .LVL369-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL370-.LVL151
	.uleb128 .LVL371-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL372-.LVL151
	.uleb128 .LVL373-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL374-.LVL151
	.uleb128 .LVL375-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL376-.LVL151
	.uleb128 .LVL377-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL378-.LVL151
	.uleb128 .LVL379-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL380-.LVL151
	.uleb128 .LVL381-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL382-.LVL151
	.uleb128 .LVL383-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL395-.LVL151
	.uleb128 .LVL396-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL400-.LVL151
	.uleb128 .LVL401-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL402-.LVL151
	.uleb128 .LVL403-.LVL151
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS168:
	.uleb128 .LVU598
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU947
	.uleb128 .LVU954
	.uleb128 .LVU957
	.uleb128 .LVU964
	.uleb128 .LVU969
	.uleb128 .LVU1094
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1305
.LLST168:
	.byte	0x6
	.quad	.LVL151
	.byte	0x4
	.uleb128 .LVL151-.LVL151
	.uleb128 .LVL155-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL151
	.uleb128 .LVL181-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL151
	.uleb128 .LVL191-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL151
	.uleb128 .LVL246-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL247-.LVL151
	.uleb128 .LVL249-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL250-.LVL151
	.uleb128 .LVL251-.LVL151
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL285-.LVL151
	.uleb128 .LVL314-.LVL151
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL323-.LVL151
	.uleb128 .LVL335-.LVL151
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL336-.LVL151
	.uleb128 .LVL362-.LVL151
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS169:
	.uleb128 .LVU601
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1755
	.uleb128 .LVU1757
	.uleb128 .LVU1757
	.uleb128 .LVU1760
	.uleb128 .LVU1767
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1858
	.uleb128 .LVU1860
	.uleb128 .LVU1861
	.uleb128 .LVU1869
	.uleb128 .LVU1870
.LLST169:
	.byte	0x6
	.quad	.LVL152
	.byte	0x4
	.uleb128 .LVL152-.LVL152
	.uleb128 .LVL155-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL152
	.uleb128 .LVL181-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL152
	.uleb128 .LVL191-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL152
	.uleb128 .LVL273-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL152
	.uleb128 .LVL423-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL152
	.uleb128 .LVL428-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL478-.LVL152
	.uleb128 .LVL480-.LVL152
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL480-.LVL152
	.uleb128 .LVL481-.LVL152
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL483-.LVL152
	.uleb128 .LVL485-.LVL152
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL515-.LVL152
	.uleb128 .LVL516-.LVL152
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL518-.LVL152
	.uleb128 .LVL519-.LVL152
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL521-.LVL152
	.uleb128 .LVL522-.LVL152
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS170:
	.uleb128 .LVU602
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU1542
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1560
	.uleb128 .LVU1807
	.uleb128 .LVU1823
	.uleb128 .LVU1831
	.uleb128 .LVU1835
	.uleb128 .LVU2003
	.uleb128 .LVU2141
	.uleb128 .LVU2150
.LLST170:
	.byte	0x6
	.quad	.LVL152
	.byte	0x4
	.uleb128 .LVL152-.LVL152
	.uleb128 .LVL155-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL152
	.uleb128 .LVL181-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL152
	.uleb128 .LVL191-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL152
	.uleb128 .LVL273-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL152
	.uleb128 .LVL423-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL152
	.uleb128 .LVL425-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL426-.LVL152
	.uleb128 .LVL428-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL428-.LVL152
	.uleb128 .LVL493-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL496-.LVL152
	.uleb128 .LVL501-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL505-.LVL152
	.uleb128 .LVL580-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL613-.LVL152
	.uleb128 .LVL614-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS171:
	.uleb128 .LVU603
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1549
	.uleb128 .LVU1560
	.uleb128 .LVU1622
	.uleb128 .LVU1761
	.uleb128 .LVU1767
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1830
	.uleb128 .LVU1831
	.uleb128 .LVU1832
	.uleb128 .LVU1833
	.uleb128 .LVU1834
	.uleb128 .LVU1835
	.uleb128 .LVU1836
	.uleb128 .LVU1837
	.uleb128 .LVU1838
	.uleb128 .LVU1839
	.uleb128 .LVU1840
	.uleb128 .LVU1847
	.uleb128 .LVU1848
	.uleb128 .LVU1849
	.uleb128 .LVU1850
	.uleb128 .LVU1857
	.uleb128 .LVU1859
	.uleb128 .LVU1860
	.uleb128 .LVU1862
	.uleb128 .LVU1869
	.uleb128 .LVU1871
	.uleb128 .LVU1872
	.uleb128 .LVU1873
	.uleb128 .LVU1874
	.uleb128 .LVU1875
	.uleb128 .LVU1882
	.uleb128 .LVU1883
	.uleb128 .LVU1884
	.uleb128 .LVU1885
	.uleb128 .LVU1892
	.uleb128 .LVU1893
	.uleb128 .LVU1894
	.uleb128 .LVU1895
	.uleb128 .LVU1902
	.uleb128 .LVU1903
	.uleb128 .LVU1904
	.uleb128 .LVU1913
	.uleb128 .LVU1914
	.uleb128 .LVU1915
	.uleb128 .LVU1916
	.uleb128 .LVU1918
	.uleb128 .LVU1925
	.uleb128 .LVU1926
	.uleb128 .LVU1927
	.uleb128 .LVU1928
	.uleb128 .LVU1935
	.uleb128 .LVU1936
	.uleb128 .LVU1943
	.uleb128 .LVU1944
	.uleb128 .LVU1945
	.uleb128 .LVU1946
	.uleb128 .LVU1947
	.uleb128 .LVU1948
	.uleb128 .LVU1949
	.uleb128 .LVU1950
	.uleb128 .LVU1951
	.uleb128 .LVU1952
	.uleb128 .LVU1959
	.uleb128 .LVU1960
	.uleb128 .LVU1961
	.uleb128 .LVU1962
	.uleb128 .LVU1963
	.uleb128 .LVU1964
	.uleb128 .LVU1971
	.uleb128 .LVU1972
	.uleb128 .LVU1973
	.uleb128 .LVU1974
	.uleb128 .LVU1981
	.uleb128 .LVU1982
.LLST171:
	.byte	0x6
	.quad	.LVL152
	.byte	0x4
	.uleb128 .LVL152-.LVL152
	.uleb128 .LVL155-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL152
	.uleb128 .LVL181-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL152
	.uleb128 .LVL191-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL152
	.uleb128 .LVL273-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL152
	.uleb128 .LVL423-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL426-.LVL152
	.uleb128 .LVL428-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL444-.LVL152
	.uleb128 .LVL482-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL483-.LVL152
	.uleb128 .LVL498-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL499-.LVL152
	.uleb128 .LVL500-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL501-.LVL152
	.uleb128 .LVL502-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL503-.LVL152
	.uleb128 .LVL504-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL505-.LVL152
	.uleb128 .LVL506-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL507-.LVL152
	.uleb128 .LVL508-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL509-.LVL152
	.uleb128 .LVL510-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL511-.LVL152
	.uleb128 .LVL512-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL513-.LVL152
	.uleb128 .LVL514-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL515-.LVL152
	.uleb128 .LVL517-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL518-.LVL152
	.uleb128 .LVL520-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL521-.LVL152
	.uleb128 .LVL523-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL524-.LVL152
	.uleb128 .LVL525-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL526-.LVL152
	.uleb128 .LVL527-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL528-.LVL152
	.uleb128 .LVL529-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL530-.LVL152
	.uleb128 .LVL531-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL532-.LVL152
	.uleb128 .LVL533-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL534-.LVL152
	.uleb128 .LVL535-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL536-.LVL152
	.uleb128 .LVL537-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL538-.LVL152
	.uleb128 .LVL541-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL542-.LVL152
	.uleb128 .LVL543-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL544-.LVL152
	.uleb128 .LVL545-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL546-.LVL152
	.uleb128 .LVL547-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL548-.LVL152
	.uleb128 .LVL549-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL550-.LVL152
	.uleb128 .LVL551-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL552-.LVL152
	.uleb128 .LVL553-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL554-.LVL152
	.uleb128 .LVL555-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL556-.LVL152
	.uleb128 .LVL557-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL558-.LVL152
	.uleb128 .LVL559-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL560-.LVL152
	.uleb128 .LVL561-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL562-.LVL152
	.uleb128 .LVL563-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL564-.LVL152
	.uleb128 .LVL565-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL566-.LVL152
	.uleb128 .LVL567-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL568-.LVL152
	.uleb128 .LVL569-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL570-.LVL152
	.uleb128 .LVL571-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL572-.LVL152
	.uleb128 .LVL573-.LVL152
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS172:
	.uleb128 .LVU604
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2129
	.uleb128 .LVU2131
	.uleb128 .LVU2131
	.uleb128 .LVU2134
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2150
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2203
	.uleb128 .LVU2204
	.uleb128 .LVU2205
	.uleb128 .LVU2206
	.uleb128 .LVU2207
	.uleb128 .LVU2208
	.uleb128 .LVU2209
	.uleb128 .LVU2210
	.uleb128 .LVU2211
	.uleb128 .LVU2212
	.uleb128 .LVU2213
	.uleb128 .LVU2214
	.uleb128 .LVU2215
	.uleb128 .LVU2223
	.uleb128 .LVU2224
	.uleb128 .LVU2356
	.uleb128 0
.LLST172:
	.byte	0x6
	.quad	.LVL152
	.byte	0x4
	.uleb128 .LVL152-.LVL152
	.uleb128 .LVL155-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL152
	.uleb128 .LVL181-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL152
	.uleb128 .LVL191-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL152
	.uleb128 .LVL273-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL152
	.uleb128 .LVL423-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL152
	.uleb128 .LVL589-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL608-.LVL152
	.uleb128 .LVL610-.LVL152
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL610-.LVL152
	.uleb128 .LVL611-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL613-.LVL152
	.uleb128 .LVL614-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL152
	.uleb128 .LVL626-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL627-.LVL152
	.uleb128 .LVL628-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL629-.LVL152
	.uleb128 .LVL630-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL631-.LVL152
	.uleb128 .LVL632-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL633-.LVL152
	.uleb128 .LVL634-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL635-.LVL152
	.uleb128 .LVL636-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL637-.LVL152
	.uleb128 .LVL638-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL639-.LVL152
	.uleb128 .LVL640-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL641-.LVL152
	.uleb128 .LVL642-.LVL152
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL669-.LVL152
	.uleb128 .LFE7032-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS173:
	.uleb128 .LVU605
	.uleb128 .LVU616
	.uleb128 .LVU672
	.uleb128 .LVU681
	.uleb128 .LVU690
	.uleb128 .LVU708
	.uleb128 .LVU709
	.uleb128 .LVU1055
	.uleb128 .LVU1057
	.uleb128 .LVU1534
	.uleb128 .LVU1541
	.uleb128 .LVU2052
	.uleb128 .LVU2052
	.uleb128 .LVU2141
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2150
	.uleb128 .LVU2180
	.uleb128 .LVU2196
	.uleb128 .LVU2204
	.uleb128 .LVU2208
	.uleb128 .LVU2356
	.uleb128 .LVU2356
	.uleb128 0
.LLST173:
	.byte	0x6
	.quad	.LVL152
	.byte	0x4
	.uleb128 .LVL152-.LVL152
	.uleb128 .LVL155-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL179-.LVL152
	.uleb128 .LVL181-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL185-.LVL152
	.uleb128 .LVL191-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL192-.LVL152
	.uleb128 .LVL273-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL274-.LVL152
	.uleb128 .LVL423-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL424-.LVL152
	.uleb128 .LVL589-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL589-.LVL152
	.uleb128 .LVL613-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL613-.LVL152
	.uleb128 .LVL614-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL614-.LVL152
	.uleb128 .LVL621-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL624-.LVL152
	.uleb128 .LVL629-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL633-.LVL152
	.uleb128 .LVL669-.LVL152
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL669-.LVL152
	.uleb128 .LFE7032-.LVL152
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS175:
	.uleb128 .LVU613
	.uleb128 .LVU616
	.uleb128 .LVU699
	.uleb128 .LVU701
.LLST175:
	.byte	0x6
	.quad	.LVL154
	.byte	0x4
	.uleb128 .LVL154-.LVL154
	.uleb128 .LVL155-.LVL154
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL187-.LVL154
	.uleb128 .LVL188-.LVL154
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS176:
	.uleb128 .LVU613
	.uleb128 .LVU616
	.uleb128 .LVU699
	.uleb128 .LVU701
.LLST176:
	.byte	0x6
	.quad	.LVL154
	.byte	0x4
	.uleb128 .LVL154-.LVL154
	.uleb128 .LVL155-.LVL154
	.uleb128 0xa
	.byte	0x3
	.quad	.LC19
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL187-.LVL154
	.uleb128 .LVL188-.LVL154
	.uleb128 0xa
	.byte	0x3
	.quad	.LC19
	.byte	0x9f
	.byte	0
.LVUS177:
	.uleb128 .LVU738
	.uleb128 .LVU774
.LLST177:
	.byte	0x8
	.quad	.LVL199
	.uleb128 .LVL207-.LVL199
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS178:
	.uleb128 .LVU742
	.uleb128 .LVU746
.LLST178:
	.byte	0x8
	.quad	.LVL201
	.uleb128 .LVL201-.LVL201
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS179:
	.uleb128 .LVU745
	.uleb128 .LVU746
.LLST179:
	.byte	0x8
	.quad	.LVL201
	.uleb128 .LVL201-.LVL201
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS181:
	.uleb128 .LVU765
	.uleb128 .LVU781
.LLST181:
	.byte	0x8
	.quad	.LVL204
	.uleb128 .LVL209-.LVL204
	.uleb128 0x1
	.byte	0x56
	.byte	0
.LVUS182:
	.uleb128 .LVU769
	.uleb128 .LVU778
	.uleb128 .LVU778
	.uleb128 .LVU780
	.uleb128 .LVU780
	.uleb128 .LVU781
.LLST182:
	.byte	0x6
	.quad	.LVL205
	.byte	0x4
	.uleb128 .LVL205-.LVL205
	.uleb128 .LVL208-.LVL205
	.uleb128 0x7
	.byte	0x93
	.uleb128 0x8
	.byte	0x52
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x4
	.uleb128 .LVL208-.LVL205
	.uleb128 .LVL209-.LVL205
	.uleb128 0xa
	.byte	0x93
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183096
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x4
	.uleb128 .LVL209-.LVL205
	.uleb128 .LVL209-.LVL205
	.uleb128 0x7
	.byte	0x93
	.uleb128 0x8
	.byte	0x59
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0
.LVUS183:
	.uleb128 .LVU796
	.uleb128 .LVU800
.LLST183:
	.byte	0x8
	.quad	.LVL212
	.uleb128 .LVL212-.LVL212
	.uleb128 0x9
	.byte	0x91
	.sleb128 -183176
	.byte	0x6
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS185:
	.uleb128 .LVU821
	.uleb128 .LVU830
	.uleb128 .LVU838
	.uleb128 .LVU864
.LLST185:
	.byte	0x6
	.quad	.LVL215
	.byte	0x4
	.uleb128 .LVL215-.LVL215
	.uleb128 .LVL219-.LVL215
	.uleb128 0x5
	.byte	0x53
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL224-.LVL215
	.uleb128 .LVL232-.LVL215
	.uleb128 0x5
	.byte	0x53
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS186:
	.uleb128 .LVU820
	.uleb128 .LVU830
	.uleb128 .LVU838
	.uleb128 .LVU864
.LLST186:
	.byte	0x6
	.quad	.LVL215
	.byte	0x4
	.uleb128 .LVL215-.LVL215
	.uleb128 .LVL219-.LVL215
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL224-.LVL215
	.uleb128 .LVL232-.LVL215
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS187:
	.uleb128 .LVU827
	.uleb128 .LVU830
	.uleb128 .LVU832
	.uleb128 .LVU833
	.uleb128 .LVU849
	.uleb128 .LVU864
.LLST187:
	.byte	0x6
	.quad	.LVL218
	.byte	0x4
	.uleb128 .LVL218-.LVL218
	.uleb128 .LVL219-.LVL218
	.uleb128 0x5
	.byte	0x51
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL220-.LVL218
	.uleb128 .LVL221-.LVL218
	.uleb128 0x6
	.byte	0x51
	.byte	0x93
	.uleb128 0x8
	.byte	0x52
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL227-.LVL218
	.uleb128 .LVL232-.LVL218
	.uleb128 0x5
	.byte	0x51
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS189:
	.uleb128 .LVU838
	.uleb128 .LVU846
	.uleb128 .LVU846
	.uleb128 .LVU849
	.uleb128 .LVU849
	.uleb128 .LVU862
.LLST189:
	.byte	0x6
	.quad	.LVL224
	.byte	0x4
	.uleb128 .LVL224-.LVL224
	.uleb128 .LVL226-.LVL224
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL226-.LVL224
	.uleb128 .LVL227-.LVL224
	.uleb128 0x3
	.byte	0x70
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL227-.LVL224
	.uleb128 .LVL230-.LVL224
	.uleb128 0x1
	.byte	0x50
	.byte	0
.LVUS191:
	.uleb128 .LVU838
	.uleb128 .LVU840
	.uleb128 .LVU851
	.uleb128 .LVU863
.LLST191:
	.byte	0x6
	.quad	.LVL224
	.byte	0x4
	.uleb128 .LVL224-.LVL224
	.uleb128 .LVL225-.LVL224
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL228-.LVL224
	.uleb128 .LVL231-.LVL224
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS192:
	.uleb128 .LVU856
	.uleb128 .LVU863
.LLST192:
	.byte	0x8
	.quad	.LVL229
	.uleb128 .LVL231-.LVL229
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS193:
	.uleb128 .LVU858
	.uleb128 .LVU863
.LLST193:
	.byte	0x8
	.quad	.LVL229
	.uleb128 .LVL231-.LVL229
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS194:
	.uleb128 .LVU858
	.uleb128 .LVU863
.LLST194:
	.byte	0x8
	.quad	.LVL229
	.uleb128 .LVL231-.LVL229
	.uleb128 0xa
	.byte	0x3
	.quad	.LC6
	.byte	0x9f
	.byte	0
.LVUS196:
	.uleb128 .LVU876
	.uleb128 .LVU888
.LLST196:
	.byte	0x8
	.quad	.LVL234
	.uleb128 .LVL236-.LVL234
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS197:
	.uleb128 .LVU880
	.uleb128 .LVU888
.LLST197:
	.byte	0x8
	.quad	.LVL235
	.uleb128 .LVL236-.LVL235
	.uleb128 0x8
	.byte	0x50
	.byte	0x93
	.uleb128 0x8
	.byte	0x52
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0
.LVUS198:
	.uleb128 .LVU916
	.uleb128 .LVU920
.LLST198:
	.byte	0x8
	.quad	.LVL240
	.uleb128 .LVL240-.LVL240
	.uleb128 0x6
	.byte	0x87
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS200:
	.uleb128 .LVU993
	.uleb128 .LVU1000
.LLST200:
	.byte	0x8
	.quad	.LVL257
	.uleb128 .LVL258-.LVL257
	.uleb128 0x6
	.byte	0x87
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS202:
	.uleb128 .LVU1045
	.uleb128 .LVU1049
	.uleb128 .LVU1059
	.uleb128 .LVU1061
.LLST202:
	.byte	0x8
	.quad	.LVL269
	.uleb128 .LVL270-.LVL269
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x8
	.quad	.LVL276
	.uleb128 .LVL276-.LVL276
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS203:
	.uleb128 .LVU1045
	.uleb128 .LVU1049
	.uleb128 .LVU1059
	.uleb128 .LVU1061
.LLST203:
	.byte	0x8
	.quad	.LVL269
	.uleb128 .LVL270-.LVL269
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x8
	.quad	.LVL276
	.uleb128 .LVL276-.LVL276
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS204:
	.uleb128 .LVU1045
	.uleb128 .LVU1049
	.uleb128 .LVU1059
	.uleb128 .LVU1061
.LLST204:
	.byte	0x8
	.quad	.LVL269
	.uleb128 .LVL270-.LVL269
	.uleb128 0x2
	.byte	0x32
	.byte	0x9f
	.byte	0x8
	.quad	.LVL276
	.uleb128 .LVL276-.LVL276
	.uleb128 0x2
	.byte	0x32
	.byte	0x9f
	.byte	0
.LVUS205:
	.uleb128 .LVU1048
	.uleb128 .LVU1049
	.uleb128 .LVU1059
	.uleb128 .LVU1083
	.uleb128 .LVU1083
	.uleb128 .LVU1109
	.uleb128 .LVU1109
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1294
	.uleb128 .LVU1294
	.uleb128 .LVU1316
	.uleb128 .LVU1316
	.uleb128 .LVU1331
.LLST205:
	.byte	0x6
	.quad	.LVL269
	.byte	0x4
	.uleb128 .LVL269-.LVL269
	.uleb128 .LVL270-.LVL269
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL276-.LVL269
	.uleb128 .LVL281-.LVL269
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL281-.LVL269
	.uleb128 .LVL289-.LVL269
	.uleb128 0x3
	.byte	0x71
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL289-.LVL269
	.uleb128 .LVL314-.LVL269
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0x31
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL323-.LVL269
	.uleb128 .LVL335-.LVL269
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0x31
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL336-.LVL269
	.uleb128 .LVL358-.LVL269
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183160
	.byte	0x6
	.byte	0x31
	.byte	0x1c
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL358-.LVL269
	.uleb128 .LVL366-.LVL269
	.uleb128 0x3
	.byte	0x71
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL366-.LVL269
	.uleb128 .LVL374-.LVL269
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS207:
	.uleb128 .LVU1052
	.uleb128 .LVU1055
.LLST207:
	.byte	0x8
	.quad	.LVL272
	.uleb128 .LVL273-.LVL272
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS208:
	.uleb128 .LVU1052
	.uleb128 .LVU1055
.LLST208:
	.byte	0x8
	.quad	.LVL272
	.uleb128 .LVL273-.LVL272
	.uleb128 0xa
	.byte	0x3
	.quad	.LC33
	.byte	0x9f
	.byte	0
.LVUS209:
	.uleb128 .LVU1079
	.uleb128 .LVU1087
.LLST209:
	.byte	0x8
	.quad	.LVL280
	.uleb128 .LVL283-.LVL280
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS210:
	.uleb128 .LVU1079
	.uleb128 .LVU1083
	.uleb128 .LVU1083
	.uleb128 .LVU1087
.LLST210:
	.byte	0x6
	.quad	.LVL280
	.byte	0x4
	.uleb128 .LVL280-.LVL280
	.uleb128 .LVL281-.LVL280
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL281-.LVL280
	.uleb128 .LVL283-.LVL280
	.uleb128 0x3
	.byte	0x71
	.sleb128 -1
	.byte	0x9f
	.byte	0
.LVUS211:
	.uleb128 .LVU1079
	.uleb128 .LVU1087
.LLST211:
	.byte	0x8
	.quad	.LVL280
	.uleb128 .LVL283-.LVL280
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS212:
	.uleb128 .LVU1082
	.uleb128 .LVU1083
	.uleb128 .LVU1083
	.uleb128 .LVU1109
	.uleb128 .LVU1109
	.uleb128 .LVU1203
	.uleb128 .LVU1225
	.uleb128 .LVU1237
	.uleb128 .LVU1244
	.uleb128 .LVU1294
	.uleb128 .LVU1294
	.uleb128 .LVU1316
.LLST212:
	.byte	0x6
	.quad	.LVL280
	.byte	0x4
	.uleb128 .LVL280-.LVL280
	.uleb128 .LVL281-.LVL280
	.uleb128 0x3
	.byte	0x71
	.sleb128 1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL281-.LVL280
	.uleb128 .LVL289-.LVL280
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL289-.LVL280
	.uleb128 .LVL314-.LVL280
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL323-.LVL280
	.uleb128 .LVL335-.LVL280
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL336-.LVL280
	.uleb128 .LVL358-.LVL280
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL358-.LVL280
	.uleb128 .LVL366-.LVL280
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS214:
	.uleb128 .LVU1100
	.uleb128 .LVU1107
.LLST214:
	.byte	0x8
	.quad	.LVL287
	.uleb128 .LVL288-.LVL287
	.uleb128 0x6
	.byte	0x87
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS216:
	.uleb128 .LVU1134
	.uleb128 .LVU1141
	.uleb128 .LVU1141
	.uleb128 .LVU1142
	.uleb128 .LVU1259
	.uleb128 .LVU1266
	.uleb128 .LVU1266
	.uleb128 .LVU1267
.LLST216:
	.byte	0x6
	.quad	.LVL296
	.byte	0x4
	.uleb128 .LVL296-.LVL296
	.uleb128 .LVL298-.LVL296
	.uleb128 0x5
	.byte	0x50
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL298-.LVL296
	.uleb128 .LVL299-.LVL296
	.uleb128 0x6
	.byte	0x7c
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL344-.LVL296
	.uleb128 .LVL345-.LVL296
	.uleb128 0x5
	.byte	0x50
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL345-.LVL296
	.uleb128 .LVL346-.LVL296
	.uleb128 0x6
	.byte	0x7c
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS217:
	.uleb128 .LVU1133
	.uleb128 .LVU1142
	.uleb128 .LVU1259
	.uleb128 .LVU1267
.LLST217:
	.byte	0x6
	.quad	.LVL296
	.byte	0x4
	.uleb128 .LVL296-.LVL296
	.uleb128 .LVL299-.LVL296
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL344-.LVL296
	.uleb128 .LVL346-.LVL296
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS218:
	.uleb128 .LVU1133
	.uleb128 .LVU1142
	.uleb128 .LVU1259
	.uleb128 .LVU1267
.LLST218:
	.byte	0x6
	.quad	.LVL296
	.byte	0x4
	.uleb128 .LVL296-.LVL296
	.uleb128 .LVL299-.LVL296
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL344-.LVL296
	.uleb128 .LVL346-.LVL296
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS219:
	.uleb128 .LVU1133
	.uleb128 .LVU1142
	.uleb128 .LVU1259
	.uleb128 .LVU1267
.LLST219:
	.byte	0x6
	.quad	.LVL296
	.byte	0x4
	.uleb128 .LVL296-.LVL296
	.uleb128 .LVL299-.LVL296
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL344-.LVL296
	.uleb128 .LVL346-.LVL296
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS221:
	.uleb128 .LVU1135
	.uleb128 .LVU1138
	.uleb128 .LVU1259
	.uleb128 .LVU1267
.LLST221:
	.byte	0x6
	.quad	.LVL296
	.byte	0x4
	.uleb128 .LVL296-.LVL296
	.uleb128 .LVL297-.LVL296
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL344-.LVL296
	.uleb128 .LVL346-.LVL296
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS222:
	.uleb128 .LVU1135
	.uleb128 .LVU1138
	.uleb128 .LVU1259
	.uleb128 .LVU1267
.LLST222:
	.byte	0x6
	.quad	.LVL296
	.byte	0x4
	.uleb128 .LVL296-.LVL296
	.uleb128 .LVL297-.LVL296
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL344-.LVL296
	.uleb128 .LVL346-.LVL296
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS223:
	.uleb128 .LVU1260
	.uleb128 .LVU1267
.LLST223:
	.byte	0x8
	.quad	.LVL344
	.uleb128 .LVL346-.LVL344
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS224:
	.uleb128 .LVU1259
	.uleb128 .LVU1267
.LLST224:
	.byte	0x8
	.quad	.LVL344
	.uleb128 .LVL346-.LVL344
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS225:
	.uleb128 .LVU1261
	.uleb128 .LVU1267
.LLST225:
	.byte	0x8
	.quad	.LVL344
	.uleb128 .LVL346-.LVL344
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS226:
	.uleb128 .LVU1261
	.uleb128 .LVU1267
.LLST226:
	.byte	0x8
	.quad	.LVL344
	.uleb128 .LVL346-.LVL344
	.uleb128 0xa
	.byte	0x3
	.quad	.LC7
	.byte	0x9f
	.byte	0
.LVUS227:
	.uleb128 .LVU1177
	.uleb128 .LVU1182
.LLST227:
	.byte	0x8
	.quad	.LVL308
	.uleb128 .LVL309-.LVL308
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS228:
	.uleb128 .LVU1177
	.uleb128 .LVU1181
	.uleb128 .LVU1181
	.uleb128 .LVU1182
.LLST228:
	.byte	0x8
	.quad	.LVL308
	.uleb128 .LVL309-.LVL308
	.uleb128 0x1
	.byte	0x54
	.byte	0x8
	.quad	.LVL309
	.uleb128 .LVL309-.LVL309
	.uleb128 0x3
	.byte	0x74
	.sleb128 -1
	.byte	0x9f
	.byte	0
.LVUS229:
	.uleb128 .LVU1177
	.uleb128 .LVU1182
.LLST229:
	.byte	0x8
	.quad	.LVL308
	.uleb128 .LVL309-.LVL308
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS230:
	.uleb128 .LVU1181
	.uleb128 .LVU1195
	.uleb128 .LVU1225
	.uleb128 .LVU1226
	.uleb128 .LVU1227
	.uleb128 .LVU1228
	.uleb128 .LVU1229
	.uleb128 .LVU1230
.LLST230:
	.byte	0x6
	.quad	.LVL309
	.byte	0x4
	.uleb128 .LVL309-.LVL309
	.uleb128 .LVL313-.LVL309
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL323-.LVL309
	.uleb128 .LVL324-.LVL309
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL325-.LVL309
	.uleb128 .LVL326-.LVL309
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL327-.LVL309
	.uleb128 .LVL328-.LVL309
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS232:
	.uleb128 .LVU1383
	.uleb128 .LVU1397
	.uleb128 .LVU1397
	.uleb128 .LVU1398
	.uleb128 .LVU1400
	.uleb128 .LVU1413
	.uleb128 .LVU1431
	.uleb128 .LVU1439
.LLST232:
	.byte	0x6
	.quad	.LVL391
	.byte	0x4
	.uleb128 .LVL391-.LVL391
	.uleb128 .LVL394-.LVL391
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL394-.LVL391
	.uleb128 .LVL395-.LVL391
	.uleb128 0x3
	.byte	0x71
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL397-.LVL391
	.uleb128 .LVL399-.LVL391
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL405-.LVL391
	.uleb128 .LVL407-.LVL391
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS233:
	.uleb128 .LVU1390
	.uleb128 .LVU1394
.LLST233:
	.byte	0x8
	.quad	.LVL393
	.uleb128 .LVL393-.LVL393
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS234:
	.uleb128 .LVU1393
	.uleb128 .LVU1394
.LLST234:
	.byte	0x8
	.quad	.LVL393
	.uleb128 .LVL393-.LVL393
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS236:
	.uleb128 .LVU1432
	.uleb128 .LVU1446
.LLST236:
	.byte	0x8
	.quad	.LVL405
	.uleb128 .LVL410-.LVL405
	.uleb128 0x5
	.byte	0x91
	.sleb128 -183008
	.byte	0x9f
	.byte	0
.LVUS237:
	.uleb128 .LVU1436
	.uleb128 .LVU1444
	.uleb128 .LVU1444
	.uleb128 .LVU1445
	.uleb128 .LVU1445
	.uleb128 .LVU1446
.LLST237:
	.byte	0x6
	.quad	.LVL406
	.byte	0x4
	.uleb128 .LVL406-.LVL406
	.uleb128 .LVL409-.LVL406
	.uleb128 0x7
	.byte	0x93
	.uleb128 0x8
	.byte	0x52
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x4
	.uleb128 .LVL409-.LVL406
	.uleb128 .LVL410-.LVL406
	.uleb128 0xa
	.byte	0x93
	.uleb128 0x8
	.byte	0x91
	.sleb128 -183000
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x4
	.uleb128 .LVL410-.LVL406
	.uleb128 .LVL410-.LVL406
	.uleb128 0x7
	.byte	0x93
	.uleb128 0x8
	.byte	0x59
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0
.LVUS238:
	.uleb128 .LVU1486
	.uleb128 .LVU1490
.LLST238:
	.byte	0x8
	.quad	.LVL416
	.uleb128 .LVL416-.LVL416
	.uleb128 0x6
	.byte	0x87
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS240:
	.uleb128 .LVU1584
	.uleb128 .LVU1591
.LLST240:
	.byte	0x8
	.quad	.LVL434
	.uleb128 .LVL435-.LVL434
	.uleb128 0x6
	.byte	0x87
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS242:
	.uleb128 .LVU1648
	.uleb128 .LVU1652
.LLST242:
	.byte	0x8
	.quad	.LVL450
	.uleb128 .LVL451-.LVL450
	.uleb128 0x2
	.byte	0x33
	.byte	0x9f
	.byte	0
.LVUS243:
	.uleb128 .LVU1648
	.uleb128 .LVU1652
.LLST243:
	.byte	0x8
	.quad	.LVL450
	.uleb128 .LVL451-.LVL450
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS244:
	.uleb128 .LVU1647
	.uleb128 .LVU1652
.LLST244:
	.byte	0x8
	.quad	.LVL450
	.uleb128 .LVL451-.LVL450
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS245:
	.uleb128 .LVU1647
	.uleb128 .LVU1652
.LLST245:
	.byte	0x8
	.quad	.LVL450
	.uleb128 .LVL451-.LVL450
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS247:
	.uleb128 .LVU1678
	.uleb128 .LVU1685
.LLST247:
	.byte	0x8
	.quad	.LVL457
	.uleb128 .LVL458-.LVL457
	.uleb128 0x6
	.byte	0x89
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS249:
	.uleb128 .LVU1712
	.uleb128 .LVU1720
	.uleb128 .LVU1720
	.uleb128 .LVU1721
	.uleb128 .LVU1904
	.uleb128 .LVU1911
	.uleb128 .LVU1911
	.uleb128 .LVU1912
.LLST249:
	.byte	0x6
	.quad	.LVL466
	.byte	0x4
	.uleb128 .LVL466-.LVL466
	.uleb128 .LVL468-.LVL466
	.uleb128 0x5
	.byte	0x50
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL468-.LVL466
	.uleb128 .LVL469-.LVL466
	.uleb128 0x8
	.byte	0x91
	.sleb128 -182960
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL538-.LVL466
	.uleb128 .LVL539-.LVL466
	.uleb128 0x5
	.byte	0x50
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL539-.LVL466
	.uleb128 .LVL540-.LVL466
	.uleb128 0x8
	.byte	0x91
	.sleb128 -182960
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS250:
	.uleb128 .LVU1711
	.uleb128 .LVU1721
	.uleb128 .LVU1904
	.uleb128 .LVU1912
.LLST250:
	.byte	0x6
	.quad	.LVL466
	.byte	0x4
	.uleb128 .LVL466-.LVL466
	.uleb128 .LVL469-.LVL466
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL538-.LVL466
	.uleb128 .LVL540-.LVL466
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS251:
	.uleb128 .LVU1711
	.uleb128 .LVU1721
	.uleb128 .LVU1904
	.uleb128 .LVU1912
.LLST251:
	.byte	0x6
	.quad	.LVL466
	.byte	0x4
	.uleb128 .LVL466-.LVL466
	.uleb128 .LVL469-.LVL466
	.uleb128 0x1
	.byte	0x5c
	.byte	0x4
	.uleb128 .LVL538-.LVL466
	.uleb128 .LVL540-.LVL466
	.uleb128 0x1
	.byte	0x5c
	.byte	0
.LVUS253:
	.uleb128 .LVU1713
	.uleb128 .LVU1717
	.uleb128 .LVU1904
	.uleb128 .LVU1912
.LLST253:
	.byte	0x6
	.quad	.LVL466
	.byte	0x4
	.uleb128 .LVL466-.LVL466
	.uleb128 .LVL467-.LVL466
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL538-.LVL466
	.uleb128 .LVL540-.LVL466
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS254:
	.uleb128 .LVU1904
	.uleb128 .LVU1912
.LLST254:
	.byte	0x8
	.quad	.LVL538
	.uleb128 .LVL540-.LVL538
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS255:
	.uleb128 .LVU1906
	.uleb128 .LVU1912
.LLST255:
	.byte	0x8
	.quad	.LVL538
	.uleb128 .LVL540-.LVL538
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS256:
	.uleb128 .LVU1906
	.uleb128 .LVU1912
.LLST256:
	.byte	0x8
	.quad	.LVL538
	.uleb128 .LVL540-.LVL538
	.uleb128 0xa
	.byte	0x3
	.quad	.LC7
	.byte	0x9f
	.byte	0
.LVUS257:
	.uleb128 .LVU1751
	.uleb128 .LVU1769
.LLST257:
	.byte	0x8
	.quad	.LVL477
	.uleb128 .LVL483-.LVL477
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS258:
	.uleb128 .LVU1755
	.uleb128 .LVU1757
	.uleb128 .LVU1757
	.uleb128 .LVU1760
	.uleb128 .LVU1767
	.uleb128 .LVU1769
.LLST258:
	.byte	0x6
	.quad	.LVL478
	.byte	0x4
	.uleb128 .LVL478-.LVL478
	.uleb128 .LVL480-.LVL478
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL480-.LVL478
	.uleb128 .LVL481-.LVL478
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL483-.LVL478
	.uleb128 .LVL483-.LVL478
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS259:
	.uleb128 .LVU1751
	.uleb128 .LVU1769
.LLST259:
	.byte	0x8
	.quad	.LVL477
	.uleb128 .LVL483-.LVL477
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS260:
	.uleb128 .LVU1756
	.uleb128 .LVU1757
	.uleb128 .LVU1757
	.uleb128 .LVU1760
	.uleb128 .LVU1767
	.uleb128 .LVU1778
	.uleb128 .LVU1857
	.uleb128 .LVU1858
	.uleb128 .LVU1860
	.uleb128 .LVU1861
	.uleb128 .LVU1869
	.uleb128 .LVU1870
.LLST260:
	.byte	0x6
	.quad	.LVL479
	.byte	0x4
	.uleb128 .LVL479-.LVL479
	.uleb128 .LVL480-.LVL479
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL480-.LVL479
	.uleb128 .LVL481-.LVL479
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL483-.LVL479
	.uleb128 .LVL485-.LVL479
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL515-.LVL479
	.uleb128 .LVL516-.LVL479
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL518-.LVL479
	.uleb128 .LVL519-.LVL479
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL521-.LVL479
	.uleb128 .LVL522-.LVL479
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS262:
	.uleb128 .LVU1763
	.uleb128 .LVU1767
.LLST262:
	.byte	0x8
	.quad	.LVL482
	.uleb128 .LVL483-.LVL482
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS263:
	.uleb128 .LVU1761
	.uleb128 .LVU1767
.LLST263:
	.byte	0x8
	.quad	.LVL482
	.uleb128 .LVL483-.LVL482
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS265:
	.uleb128 .LVU1764
	.uleb128 .LVU1767
.LLST265:
	.byte	0x8
	.quad	.LVL482
	.uleb128 .LVL483-.LVL482
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS266:
	.uleb128 .LVU1764
	.uleb128 .LVU1767
.LLST266:
	.byte	0x8
	.quad	.LVL482
	.uleb128 .LVL483-.LVL482
	.uleb128 0xa
	.byte	0x3
	.quad	.LC33
	.byte	0x9f
	.byte	0
.LVUS268:
	.uleb128 .LVU1812
	.uleb128 .LVU1816
.LLST268:
	.byte	0x8
	.quad	.LVL494
	.uleb128 .LVL494-.LVL494
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS269:
	.uleb128 .LVU1812
	.uleb128 .LVU1816
.LLST269:
	.byte	0x8
	.quad	.LVL494
	.uleb128 .LVL494-.LVL494
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS270:
	.uleb128 .LVU1815
	.uleb128 .LVU1828
	.uleb128 .LVU1829
	.uleb128 .LVU1835
.LLST270:
	.byte	0x6
	.quad	.LVL494
	.byte	0x4
	.uleb128 .LVL494-.LVL494
	.uleb128 .LVL498-.LVL494
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0x4
	.uleb128 .LVL499-.LVL494
	.uleb128 .LVL505-.LVL494
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183160
	.byte	0
.LVUS272:
	.uleb128 .LVU2082
	.uleb128 .LVU2089
.LLST272:
	.byte	0x8
	.quad	.LVL598
	.uleb128 .LVL599-.LVL598
	.uleb128 0x6
	.byte	0x89
	.sleb128 0
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS274:
	.uleb128 .LVU2125
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2151
.LLST274:
	.byte	0x8
	.quad	.LVL607
	.uleb128 .LVL613-.LVL607
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0x8
	.quad	.LVL614
	.uleb128 .LVL614-.LVL614
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS275:
	.uleb128 .LVU2129
	.uleb128 .LVU2131
	.uleb128 .LVU2131
	.uleb128 .LVU2134
	.uleb128 .LVU2150
	.uleb128 .LVU2151
.LLST275:
	.byte	0x6
	.quad	.LVL608
	.byte	0x4
	.uleb128 .LVL608-.LVL608
	.uleb128 .LVL610-.LVL608
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL610-.LVL608
	.uleb128 .LVL611-.LVL608
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL614-.LVL608
	.uleb128 .LVL614-.LVL608
	.uleb128 0x1
	.byte	0x5f
	.byte	0
.LVUS276:
	.uleb128 .LVU2125
	.uleb128 .LVU2141
	.uleb128 .LVU2150
	.uleb128 .LVU2151
.LLST276:
	.byte	0x8
	.quad	.LVL607
	.uleb128 .LVL613-.LVL607
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0x8
	.quad	.LVL614
	.uleb128 .LVL614-.LVL614
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0
.LVUS277:
	.uleb128 .LVU2130
	.uleb128 .LVU2131
	.uleb128 .LVU2131
	.uleb128 .LVU2134
	.uleb128 .LVU2150
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2203
	.uleb128 .LVU2204
	.uleb128 .LVU2205
	.uleb128 .LVU2206
	.uleb128 .LVU2207
	.uleb128 .LVU2208
	.uleb128 .LVU2209
	.uleb128 .LVU2210
	.uleb128 .LVU2211
	.uleb128 .LVU2212
	.uleb128 .LVU2213
	.uleb128 .LVU2214
	.uleb128 .LVU2215
	.uleb128 .LVU2223
	.uleb128 .LVU2224
.LLST277:
	.byte	0x6
	.quad	.LVL609
	.byte	0x4
	.uleb128 .LVL609-.LVL609
	.uleb128 .LVL610-.LVL609
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL610-.LVL609
	.uleb128 .LVL611-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL614-.LVL609
	.uleb128 .LVL626-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL627-.LVL609
	.uleb128 .LVL628-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL629-.LVL609
	.uleb128 .LVL630-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL631-.LVL609
	.uleb128 .LVL632-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL633-.LVL609
	.uleb128 .LVL634-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL635-.LVL609
	.uleb128 .LVL636-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL637-.LVL609
	.uleb128 .LVL638-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL639-.LVL609
	.uleb128 .LVL640-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0x4
	.uleb128 .LVL641-.LVL609
	.uleb128 .LVL642-.LVL609
	.uleb128 0x1
	.byte	0x5f
	.byte	0
.LVUS279:
	.uleb128 .LVU2137
	.uleb128 .LVU2141
.LLST279:
	.byte	0x8
	.quad	.LVL612
	.uleb128 .LVL613-.LVL612
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183184
	.byte	0
.LVUS280:
	.uleb128 .LVU2135
	.uleb128 .LVU2141
.LLST280:
	.byte	0x8
	.quad	.LVL612
	.uleb128 .LVL613-.LVL612
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS282:
	.uleb128 .LVU2138
	.uleb128 .LVU2141
.LLST282:
	.byte	0x8
	.quad	.LVL612
	.uleb128 .LVL613-.LVL612
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS283:
	.uleb128 .LVU2138
	.uleb128 .LVU2141
.LLST283:
	.byte	0x8
	.quad	.LVL612
	.uleb128 .LVL613-.LVL612
	.uleb128 0xa
	.byte	0x3
	.quad	.LC33
	.byte	0x9f
	.byte	0
.LVUS285:
	.uleb128 .LVU2185
	.uleb128 .LVU2189
.LLST285:
	.byte	0x8
	.quad	.LVL622
	.uleb128 .LVL622-.LVL622
	.uleb128 0x5
	.byte	0x91
	.sleb128 -182848
	.byte	0x9f
	.byte	0
.LVUS286:
	.uleb128 .LVU2185
	.uleb128 .LVU2189
.LLST286:
	.byte	0x8
	.quad	.LVL622
	.uleb128 .LVL622-.LVL622
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS287:
	.uleb128 .LVU2188
	.uleb128 .LVU2201
	.uleb128 .LVU2202
	.uleb128 .LVU2208
.LLST287:
	.byte	0x6
	.quad	.LVL622
	.byte	0x4
	.uleb128 .LVL622-.LVL622
	.uleb128 .LVL626-.LVL622
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0x4
	.uleb128 .LVL627-.LVL622
	.uleb128 .LVL633-.LVL622
	.uleb128 0x4
	.byte	0x91
	.sleb128 -183192
	.byte	0
.LVUS0:
	.uleb128 0
	.uleb128 .LVU7
	.uleb128 .LVU7
	.uleb128 .LVU24
	.uleb128 .LVU24
	.uleb128 .LVU25
	.uleb128 .LVU25
	.uleb128 0
.LLST0:
	.byte	0x6
	.quad	.LVL0
	.byte	0x4
	.uleb128 .LVL0-.LVL0
	.uleb128 .LVL2-.LVL0
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL2-.LVL0
	.uleb128 .LVL7-.LVL0
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL7-.LVL0
	.uleb128 .LVL8-.LVL0
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL8-.LVL0
	.uleb128 .LFE7026-.LVL0
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS1:
	.uleb128 0
	.uleb128 .LVU6
	.uleb128 .LVU6
	.uleb128 .LVU8
	.uleb128 .LVU8
	.uleb128 0
.LLST1:
	.byte	0x6
	.quad	.LVL0
	.byte	0x4
	.uleb128 .LVL0-.LVL0
	.uleb128 .LVL1-.LVL0
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL1-.LVL0
	.uleb128 .LVL3-1-.LVL0
	.uleb128 0x1
	.byte	0x59
	.byte	0x4
	.uleb128 .LVL3-1-.LVL0
	.uleb128 .LFE7026-.LVL0
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS3:
	.uleb128 .LVU9
	.uleb128 .LVU22
	.uleb128 .LVU25
	.uleb128 .LVU31
	.uleb128 .LVU33
	.uleb128 0
.LLST3:
	.byte	0x6
	.quad	.LVL3
	.byte	0x4
	.uleb128 .LVL3-.LVL3
	.uleb128 .LVL6-.LVL3
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL8-.LVL3
	.uleb128 .LVL11-.LVL3
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL12-.LVL3
	.uleb128 .LFE7026-.LVL3
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS4:
	.uleb128 .LVU9
	.uleb128 .LVU22
	.uleb128 .LVU25
	.uleb128 .LVU26
	.uleb128 .LVU26
	.uleb128 .LVU31
	.uleb128 .LVU33
	.uleb128 0
.LLST4:
	.byte	0x6
	.quad	.LVL3
	.byte	0x4
	.uleb128 .LVL3-.LVL3
	.uleb128 .LVL6-.LVL3
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL8-.LVL3
	.uleb128 .LVL9-.LVL3
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL9-.LVL3
	.uleb128 .LVL11-.LVL3
	.uleb128 0x3
	.byte	0x91
	.sleb128 -64
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL12-.LVL3
	.uleb128 .LFE7026-.LVL3
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS5:
	.uleb128 .LVU12
	.uleb128 .LVU22
	.uleb128 .LVU25
	.uleb128 .LVU28
	.uleb128 .LVU28
	.uleb128 .LVU31
	.uleb128 .LVU33
	.uleb128 .LVU35
	.uleb128 .LVU35
	.uleb128 0
.LLST5:
	.byte	0x6
	.quad	.LVL4
	.byte	0x4
	.uleb128 .LVL4-.LVL4
	.uleb128 .LVL6-.LVL4
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL8-.LVL4
	.uleb128 .LVL10-.LVL4
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL10-.LVL4
	.uleb128 .LVL11-.LVL4
	.uleb128 0x3
	.byte	0x78
	.sleb128 -1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL12-.LVL4
	.uleb128 .LVL13-.LVL4
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL13-.LVL4
	.uleb128 .LFE7026-.LVL4
	.uleb128 0x3
	.byte	0x78
	.sleb128 -1
	.byte	0x9f
	.byte	0
.LVUS7:
	.uleb128 .LVU19
	.uleb128 .LVU22
	.uleb128 .LVU33
	.uleb128 0
.LLST7:
	.byte	0x6
	.quad	.LVL5
	.byte	0x4
	.uleb128 .LVL5-.LVL5
	.uleb128 .LVL6-.LVL5
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL12-.LVL5
	.uleb128 .LFE7026-.LVL5
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS8:
	.uleb128 .LVU19
	.uleb128 .LVU22
	.uleb128 .LVU33
	.uleb128 0
.LLST8:
	.byte	0x6
	.quad	.LVL5
	.byte	0x4
	.uleb128 .LVL5-.LVL5
	.uleb128 .LVL6-.LVL5
	.uleb128 0xa
	.byte	0x3
	.quad	.LC1
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL12-.LVL5
	.uleb128 .LFE7026-.LVL5
	.uleb128 0xa
	.byte	0x3
	.quad	.LC1
	.byte	0x9f
	.byte	0
.LVUS9:
	.uleb128 0
	.uleb128 .LVU62
	.uleb128 .LVU62
	.uleb128 .LVU110
	.uleb128 .LVU110
	.uleb128 .LVU115
	.uleb128 .LVU115
	.uleb128 .LVU122
	.uleb128 .LVU122
	.uleb128 .LVU127
	.uleb128 .LVU127
	.uleb128 0
.LLST9:
	.byte	0x6
	.quad	.LVL16
	.byte	0x4
	.uleb128 .LVL16-.LVL16
	.uleb128 .LVL18-.LVL16
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL18-.LVL16
	.uleb128 .LVL26-.LVL16
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL26-.LVL16
	.uleb128 .LVL28-.LVL16
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL28-.LVL16
	.uleb128 .LVL30-.LVL16
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL30-.LVL16
	.uleb128 .LVL33-.LVL16
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL33-.LVL16
	.uleb128 .LFE7013-.LVL16
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS10:
	.uleb128 0
	.uleb128 .LVU70
	.uleb128 .LVU70
	.uleb128 .LVU82
	.uleb128 .LVU82
	.uleb128 .LVU115
	.uleb128 .LVU115
	.uleb128 .LVU122
	.uleb128 .LVU122
	.uleb128 .LVU127
	.uleb128 .LVU127
	.uleb128 0
.LLST10:
	.byte	0x6
	.quad	.LVL16
	.byte	0x4
	.uleb128 .LVL16-.LVL16
	.uleb128 .LVL20-1-.LVL16
	.uleb128 0x1
	.byte	0x58
	.byte	0x4
	.uleb128 .LVL20-1-.LVL16
	.uleb128 .LVL23-.LVL16
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL23-.LVL16
	.uleb128 .LVL28-.LVL16
	.uleb128 0x2
	.byte	0x75
	.sleb128 8
	.byte	0x4
	.uleb128 .LVL28-.LVL16
	.uleb128 .LVL30-.LVL16
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL30-.LVL16
	.uleb128 .LVL33-.LVL16
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x58
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL33-.LVL16
	.uleb128 .LFE7013-.LVL16
	.uleb128 0x1
	.byte	0x54
	.byte	0
.LVUS11:
	.uleb128 .LVU52
	.uleb128 .LVU123
	.uleb128 .LVU127
	.uleb128 0
.LLST11:
	.byte	0x6
	.quad	.LVL17
	.byte	0x4
	.uleb128 .LVL17-.LVL17
	.uleb128 .LVL31-.LVL17
	.uleb128 0xa
	.byte	0x30
	.byte	0x9f
	.byte	0x93
	.uleb128 0x8
	.byte	0x30
	.byte	0x9f
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0x4
	.uleb128 .LVL33-.LVL17
	.uleb128 .LFE7013-.LVL17
	.uleb128 0xa
	.byte	0x30
	.byte	0x9f
	.byte	0x93
	.uleb128 0x8
	.byte	0x30
	.byte	0x9f
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0
.LVUS12:
	.uleb128 .LVU71
	.uleb128 .LVU76
	.uleb128 .LVU76
	.uleb128 .LVU115
	.uleb128 .LVU129
	.uleb128 .LVU131
	.uleb128 .LVU131
	.uleb128 .LVU139
.LLST12:
	.byte	0x6
	.quad	.LVL21
	.byte	0x4
	.uleb128 .LVL21-.LVL21
	.uleb128 .LVL22-.LVL21
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL22-.LVL21
	.uleb128 .LVL28-.LVL21
	.uleb128 0x1
	.byte	0x55
	.byte	0x4
	.uleb128 .LVL34-.LVL21
	.uleb128 .LVL35-1-.LVL21
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL35-1-.LVL21
	.uleb128 .LVL37-.LVL21
	.uleb128 0x1
	.byte	0x55
	.byte	0
.LVUS13:
	.uleb128 .LVU113
	.uleb128 .LVU115
.LLST13:
	.byte	0x8
	.quad	.LVL27
	.uleb128 .LVL28-.LVL27
	.uleb128 0x9
	.byte	0x55
	.byte	0x93
	.uleb128 0x8
	.byte	0x31
	.byte	0x9f
	.byte	0x93
	.uleb128 0x1
	.byte	0x93
	.uleb128 0x7
	.byte	0
.LVUS14:
	.uleb128 .LVU99
	.uleb128 .LVU110
	.uleb128 .LVU110
	.uleb128 .LVU111
.LLST14:
	.byte	0x6
	.quad	.LVL24
	.byte	0x4
	.uleb128 .LVL24-.LVL24
	.uleb128 .LVL26-.LVL24
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL26-.LVL24
	.uleb128 .LVL27-.LVL24
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS15:
	.uleb128 .LVU99
	.uleb128 .LVU111
.LLST15:
	.byte	0x8
	.quad	.LVL24
	.uleb128 .LVL27-.LVL24
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS16:
	.uleb128 .LVU99
	.uleb128 .LVU111
.LLST16:
	.byte	0x8
	.quad	.LVL24
	.uleb128 .LVL27-.LVL24
	.uleb128 0x1
	.byte	0x50
	.byte	0
.LVUS17:
	.uleb128 .LVU99
	.uleb128 .LVU111
.LLST17:
	.byte	0x8
	.quad	.LVL24
	.uleb128 .LVL27-.LVL24
	.uleb128 0x1
	.byte	0x5d
	.byte	0
.LVUS18:
	.uleb128 .LVU102
	.uleb128 .LVU110
	.uleb128 .LVU110
	.uleb128 .LVU111
.LLST18:
	.byte	0x6
	.quad	.LVL25
	.byte	0x4
	.uleb128 .LVL25-.LVL25
	.uleb128 .LVL26-.LVL25
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL26-.LVL25
	.uleb128 .LVL27-.LVL25
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS19:
	.uleb128 .LVU102
	.uleb128 .LVU111
.LLST19:
	.byte	0x8
	.quad	.LVL25
	.uleb128 .LVL27-.LVL25
	.uleb128 0x2
	.byte	0x31
	.byte	0x9f
	.byte	0
.LVUS20:
	.uleb128 .LVU102
	.uleb128 .LVU111
.LLST20:
	.byte	0x8
	.quad	.LVL25
	.uleb128 .LVL27-.LVL25
	.uleb128 0x1
	.byte	0x50
	.byte	0
.LVUS21:
	.uleb128 .LVU102
	.uleb128 .LVU111
.LLST21:
	.byte	0x8
	.quad	.LVL25
	.uleb128 .LVL27-.LVL25
	.uleb128 0x1
	.byte	0x5d
	.byte	0
.LVUS23:
	.uleb128 .LVU116
	.uleb128 .LVU119
	.uleb128 .LVU127
	.uleb128 .LVU129
.LLST23:
	.byte	0x6
	.quad	.LVL28
	.byte	0x4
	.uleb128 .LVL28-.LVL28
	.uleb128 .LVL29-.LVL28
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL33-.LVL28
	.uleb128 .LVL34-.LVL28
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS24:
	.uleb128 .LVU116
	.uleb128 .LVU119
	.uleb128 .LVU127
	.uleb128 .LVU129
.LLST24:
	.byte	0x6
	.quad	.LVL28
	.byte	0x4
	.uleb128 .LVL28-.LVL28
	.uleb128 .LVL29-.LVL28
	.uleb128 0xa
	.byte	0x3
	.quad	.LC3
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL33-.LVL28
	.uleb128 .LVL34-.LVL28
	.uleb128 0xa
	.byte	0x3
	.quad	.LC3
	.byte	0x9f
	.byte	0
.LVUS25:
	.uleb128 .LVU136
	.uleb128 .LVU139
.LLST25:
	.byte	0x8
	.quad	.LVL36
	.uleb128 .LVL37-.LVL36
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS26:
	.uleb128 .LVU136
	.uleb128 .LVU139
.LLST26:
	.byte	0x8
	.quad	.LVL36
	.uleb128 .LVL37-.LVL36
	.uleb128 0xa
	.byte	0x3
	.quad	.LC4
	.byte	0x9f
	.byte	0
.LVUS28:
	.uleb128 .LVU144
	.uleb128 0
.LLST28:
	.byte	0x8
	.quad	.LVL38
	.uleb128 .LFE7013-.LVL38
	.uleb128 0x1
	.byte	0x53
	.byte	0
.LVUS60:
	.uleb128 0
	.uleb128 .LVU310
	.uleb128 .LVU310
	.uleb128 .LVU316
	.uleb128 .LVU316
	.uleb128 .LVU318
	.uleb128 .LVU318
	.uleb128 0
.LLST60:
	.byte	0x6
	.quad	.LVL66
	.byte	0x4
	.uleb128 .LVL66-.LVL66
	.uleb128 .LVL76-.LVL66
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL76-.LVL66
	.uleb128 .LVL80-.LVL66
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL80-.LVL66
	.uleb128 .LVL81-1-.LVL66
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL81-1-.LVL66
	.uleb128 .LFE7010-.LVL66
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0
.LVUS61:
	.uleb128 0
	.uleb128 .LVU294
	.uleb128 .LVU294
	.uleb128 .LVU313
	.uleb128 .LVU313
	.uleb128 .LVU316
	.uleb128 .LVU316
	.uleb128 .LVU318
	.uleb128 .LVU318
	.uleb128 .LVU321
	.uleb128 .LVU321
	.uleb128 0
.LLST61:
	.byte	0x6
	.quad	.LVL66
	.byte	0x4
	.uleb128 .LVL66-.LVL66
	.uleb128 .LVL72-.LVL66
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL72-.LVL66
	.uleb128 .LVL78-.LVL66
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL78-.LVL66
	.uleb128 .LVL80-.LVL66
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL80-.LVL66
	.uleb128 .LVL81-1-.LVL66
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL81-1-.LVL66
	.uleb128 .LVL82-.LVL66
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL82-.LVL66
	.uleb128 .LFE7010-.LVL66
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS62:
	.uleb128 0
	.uleb128 .LVU277
	.uleb128 .LVU277
	.uleb128 .LVU278
	.uleb128 .LVU278
	.uleb128 .LVU302
	.uleb128 .LVU316
	.uleb128 .LVU322
.LLST62:
	.byte	0x6
	.quad	.LVL66
	.byte	0x4
	.uleb128 .LVL66-.LVL66
	.uleb128 .LVL67-.LVL66
	.uleb128 0x2
	.byte	0x78
	.sleb128 0
	.byte	0x4
	.uleb128 .LVL67-.LVL66
	.uleb128 .LVL68-.LVL66
	.uleb128 0x9
	.byte	0x54
	.byte	0xf0
	.byte	0x93
	.uleb128 0x8
	.byte	0x78
	.sleb128 8
	.byte	0xf0
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL68-.LVL66
	.uleb128 .LVL75-.LVL66
	.uleb128 0x6
	.byte	0x54
	.byte	0x93
	.uleb128 0x8
	.byte	0x55
	.byte	0x93
	.uleb128 0x8
	.byte	0x4
	.uleb128 .LVL80-.LVL66
	.uleb128 .LVL83-.LVL66
	.uleb128 0x6
	.byte	0x54
	.byte	0x93
	.uleb128 0x8
	.byte	0x55
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS64:
	.uleb128 .LVU281
	.uleb128 .LVU310
	.uleb128 .LVU310
	.uleb128 .LVU316
.LLST64:
	.byte	0x6
	.quad	.LVL69
	.byte	0x4
	.uleb128 .LVL69-.LVL69
	.uleb128 .LVL76-.LVL69
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL76-.LVL69
	.uleb128 .LVL80-.LVL69
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0
.LVUS65:
	.uleb128 .LVU281
	.uleb128 .LVU316
.LLST65:
	.byte	0x8
	.quad	.LVL69
	.uleb128 .LVL80-.LVL69
	.uleb128 0x6
	.byte	0xa0
	.secrel32	.Ldebug_info0+13736
	.sleb128 0
	.byte	0
.LVUS67:
	.uleb128 .LVU287
	.uleb128 .LVU299
.LLST67:
	.byte	0x8
	.quad	.LVL70
	.uleb128 .LVL74-.LVL70
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS68:
	.uleb128 .LVU287
	.uleb128 .LVU299
.LLST68:
	.byte	0x8
	.quad	.LVL70
	.uleb128 .LVL74-.LVL70
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS69:
	.uleb128 .LVU287
	.uleb128 .LVU296
	.uleb128 .LVU296
	.uleb128 .LVU299
.LLST69:
	.byte	0x6
	.quad	.LVL70
	.byte	0x4
	.uleb128 .LVL70-.LVL70
	.uleb128 .LVL73-.LVL70
	.uleb128 0x5
	.byte	0x78
	.sleb128 0
	.byte	0x6
	.byte	0x23
	.uleb128 0x10
	.byte	0x4
	.uleb128 .LVL73-.LVL70
	.uleb128 .LVL74-.LVL70
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS72:
	.uleb128 .LVU290
	.uleb128 .LVU299
.LLST72:
	.byte	0x8
	.quad	.LVL71
	.uleb128 .LVL74-.LVL71
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS73:
	.uleb128 .LVU290
	.uleb128 .LVU299
.LLST73:
	.byte	0x8
	.quad	.LVL71
	.uleb128 .LVL74-.LVL71
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS74:
	.uleb128 .LVU290
	.uleb128 .LVU296
	.uleb128 .LVU296
	.uleb128 .LVU299
.LLST74:
	.byte	0x6
	.quad	.LVL71
	.byte	0x4
	.uleb128 .LVL71-.LVL71
	.uleb128 .LVL73-.LVL71
	.uleb128 0x5
	.byte	0x78
	.sleb128 0
	.byte	0x6
	.byte	0x23
	.uleb128 0x10
	.byte	0x4
	.uleb128 .LVL73-.LVL71
	.uleb128 .LVL74-.LVL71
	.uleb128 0x1
	.byte	0x51
	.byte	0
.LVUS54:
	.uleb128 0
	.uleb128 .LVU230
	.uleb128 .LVU230
	.uleb128 .LVU270
	.uleb128 .LVU270
	.uleb128 0
.LLST54:
	.byte	0x6
	.quad	.LVL54
	.byte	0x4
	.uleb128 .LVL54-.LVL54
	.uleb128 .LVL55-.LVL54
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL55-.LVL54
	.uleb128 .LVL65-.LVL54
	.uleb128 0x1
	.byte	0x55
	.byte	0x4
	.uleb128 .LVL65-.LVL54
	.uleb128 .LFE7009-.LVL54
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0
.LVUS55:
	.uleb128 0
	.uleb128 .LVU230
	.uleb128 .LVU230
	.uleb128 .LVU259
	.uleb128 .LVU259
	.uleb128 0
.LLST55:
	.byte	0x6
	.quad	.LVL54
	.byte	0x4
	.uleb128 .LVL54-.LVL54
	.uleb128 .LVL55-.LVL54
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL55-.LVL54
	.uleb128 .LVL63-.LVL54
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL63-.LVL54
	.uleb128 .LFE7009-.LVL54
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS56:
	.uleb128 0
	.uleb128 .LVU230
	.uleb128 .LVU230
	.uleb128 .LVU269
	.uleb128 .LVU269
	.uleb128 0
.LLST56:
	.byte	0x6
	.quad	.LVL54
	.byte	0x4
	.uleb128 .LVL54-.LVL54
	.uleb128 .LVL55-.LVL54
	.uleb128 0x1
	.byte	0x58
	.byte	0x4
	.uleb128 .LVL55-.LVL54
	.uleb128 .LVL64-.LVL54
	.uleb128 0x1
	.byte	0x54
	.byte	0x4
	.uleb128 .LVL64-.LVL54
	.uleb128 .LFE7009-.LVL54
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x58
	.byte	0x9f
	.byte	0
.LVUS57:
	.uleb128 .LVU233
	.uleb128 .LVU239
	.uleb128 .LVU239
	.uleb128 .LVU248
	.uleb128 .LVU249
	.uleb128 .LVU254
	.uleb128 .LVU258
	.uleb128 0
.LLST57:
	.byte	0x6
	.quad	.LVL55
	.byte	0x4
	.uleb128 .LVL55-.LVL55
	.uleb128 .LVL56-.LVL55
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL56-.LVL55
	.uleb128 .LVL57-.LVL55
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL58-.LVL55
	.uleb128 .LVL60-.LVL55
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL62-.LVL55
	.uleb128 .LFE7009-.LVL55
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS59:
	.uleb128 .LVU235
	.uleb128 .LVU239
	.uleb128 .LVU239
	.uleb128 .LVU255
	.uleb128 .LVU258
	.uleb128 .LVU259
.LLST59:
	.byte	0x6
	.quad	.LVL55
	.byte	0x4
	.uleb128 .LVL55-.LVL55
	.uleb128 .LVL56-.LVL55
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0x4
	.uleb128 .LVL56-.LVL55
	.uleb128 .LVL61-1-.LVL55
	.uleb128 0x1
	.byte	0x50
	.byte	0x4
	.uleb128 .LVL62-.LVL55
	.uleb128 .LVL63-.LVL55
	.uleb128 0x1
	.byte	0x50
	.byte	0
.LVUS30:
	.uleb128 .LVU157
	.uleb128 0
.LLST30:
	.byte	0x8
	.quad	.LVL40
	.uleb128 .LFE7007-.LVL40
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS32:
	.uleb128 .LVU159
	.uleb128 0
.LLST32:
	.byte	0x8
	.quad	.LVL40
	.uleb128 .LFE7007-.LVL40
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS33:
	.uleb128 .LVU169
	.uleb128 0
.LLST33:
	.byte	0x8
	.quad	.LVL42
	.uleb128 .LFE7038-.LVL42
	.uleb128 0x5
	.byte	0x51
	.byte	0x93
	.uleb128 0x8
	.byte	0x93
	.uleb128 0x8
	.byte	0
.LVUS35:
	.uleb128 .LVU170
	.uleb128 .LVU174
	.uleb128 .LVU177
	.uleb128 0
.LLST35:
	.byte	0x6
	.quad	.LVL42
	.byte	0x4
	.uleb128 .LVL42-.LVL42
	.uleb128 .LVL43-.LVL42
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL44-.LVL42
	.uleb128 .LFE7038-.LVL42
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS36:
	.uleb128 .LVU170
	.uleb128 .LVU174
	.uleb128 .LVU177
	.uleb128 0
.LLST36:
	.byte	0x6
	.quad	.LVL42
	.byte	0x4
	.uleb128 .LVL42-.LVL42
	.uleb128 .LVL43-.LVL42
	.uleb128 0x1
	.byte	0x58
	.byte	0x4
	.uleb128 .LVL44-.LVL42
	.uleb128 .LFE7038-.LVL42
	.uleb128 0x1
	.byte	0x58
	.byte	0
.LVUS38:
	.uleb128 .LVU178
	.uleb128 0
.LLST38:
	.byte	0x8
	.quad	.LVL44
	.uleb128 .LFE7038-.LVL44
	.uleb128 0x1
	.byte	0x58
	.byte	0
.LVUS39:
	.uleb128 .LVU177
	.uleb128 0
.LLST39:
	.byte	0x8
	.quad	.LVL44
	.uleb128 .LFE7038-.LVL44
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS41:
	.uleb128 .LVU179
	.uleb128 0
.LLST41:
	.byte	0x8
	.quad	.LVL44
	.uleb128 .LFE7038-.LVL44
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS42:
	.uleb128 0
	.uleb128 .LVU220
	.uleb128 .LVU220
	.uleb128 0
.LLST42:
	.byte	0x6
	.quad	.LVL45
	.byte	0x4
	.uleb128 .LVL45-.LVL45
	.uleb128 .LVL50-.LVL45
	.uleb128 0x1
	.byte	0x52
	.byte	0x4
	.uleb128 .LVL50-.LVL45
	.uleb128 .LFE7008-.LVL45
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x52
	.byte	0x9f
	.byte	0
.LVUS43:
	.uleb128 0
	.uleb128 .LVU202
	.uleb128 .LVU202
	.uleb128 .LVU227
	.uleb128 .LVU227
	.uleb128 0
.LLST43:
	.byte	0x6
	.quad	.LVL45
	.byte	0x4
	.uleb128 .LVL45-.LVL45
	.uleb128 .LVL48-.LVL45
	.uleb128 0x1
	.byte	0x51
	.byte	0x4
	.uleb128 .LVL48-.LVL45
	.uleb128 .LVL53-.LVL45
	.uleb128 0x1
	.byte	0x53
	.byte	0x4
	.uleb128 .LVL53-.LVL45
	.uleb128 .LFE7008-.LVL45
	.uleb128 0x4
	.byte	0xa3
	.uleb128 0x1
	.byte	0x51
	.byte	0x9f
	.byte	0
.LVUS45:
	.uleb128 .LVU197
	.uleb128 .LVU209
.LLST45:
	.byte	0x8
	.quad	.LVL46
	.uleb128 .LVL49-.LVL46
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS46:
	.uleb128 .LVU197
	.uleb128 .LVU209
.LLST46:
	.byte	0x8
	.quad	.LVL46
	.uleb128 .LVL49-.LVL46
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS47:
	.uleb128 .LVU197
	.uleb128 .LVU209
.LLST47:
	.byte	0x8
	.quad	.LVL46
	.uleb128 .LVL49-.LVL46
	.uleb128 0x2
	.byte	0x70
	.sleb128 16
	.byte	0
.LVUS50:
	.uleb128 .LVU200
	.uleb128 .LVU209
.LLST50:
	.byte	0x8
	.quad	.LVL47
	.uleb128 .LVL49-.LVL47
	.uleb128 0x1
	.byte	0x52
	.byte	0
.LVUS51:
	.uleb128 .LVU200
	.uleb128 .LVU209
.LLST51:
	.byte	0x8
	.quad	.LVL47
	.uleb128 .LVL49-.LVL47
	.uleb128 0x2
	.byte	0x30
	.byte	0x9f
	.byte	0
.LVUS52:
	.uleb128 .LVU200
	.uleb128 .LVU209
.LLST52:
	.byte	0x8
	.quad	.LVL47
	.uleb128 .LVL49-.LVL47
	.uleb128 0x2
	.byte	0x70
	.sleb128 16
	.byte	0
.Ldebug_loc3:
	.section	.debug_aranges,"dr"
	.long	0x3c
	.word	0x2
	.secrel32	.Ldebug_info0
	.byte	0x8
	.byte	0
	.word	0
	.word	0
	.quad	.Ltext0
	.quad	.Letext0-.Ltext0
	.quad	.LFB7032
	.quad	.LFE7032-.LFB7032
	.quad	0
	.quad	0
	.section	.debug_rnglists,"dr"
.Ldebug_ranges0:
	.long	.Ldebug_ranges3-.Ldebug_ranges2
.Ldebug_ranges2:
	.word	0x5
	.byte	0x8
	.byte	0
	.long	0
.LLRL2:
	.byte	0x5
	.quad	.LBB125
	.byte	0x4
	.uleb128 .LBB125-.LBB125
	.uleb128 .LBE125-.LBB125
	.byte	0x4
	.uleb128 .LBB133-.LBB125
	.uleb128 .LBE133-.LBB125
	.byte	0x4
	.uleb128 .LBB134-.LBB125
	.uleb128 .LBE134-.LBB125
	.byte	0
.LLRL6:
	.byte	0x5
	.quad	.LBB127
	.byte	0x4
	.uleb128 .LBB127-.LBB127
	.uleb128 .LBE127-.LBB127
	.byte	0x4
	.uleb128 .LBB130-.LBB127
	.uleb128 .LBE130-.LBB127
	.byte	0
.LLRL22:
	.byte	0x5
	.quad	.LBB153
	.byte	0x4
	.uleb128 .LBB153-.LBB153
	.uleb128 .LBE153-.LBB153
	.byte	0x4
	.uleb128 .LBB156-.LBB153
	.uleb128 .LBE156-.LBB153
	.byte	0
.LLRL27:
	.byte	0x5
	.quad	.LBB159
	.byte	0x4
	.uleb128 .LBB159-.LBB159
	.uleb128 .LBE159-.LBB159
	.byte	0x4
	.uleb128 .LBB162-.LBB159
	.uleb128 .LBE162-.LBB159
	.byte	0
.LLRL29:
	.byte	0x5
	.quad	.LBB167
	.byte	0x4
	.uleb128 .LBB167-.LBB167
	.uleb128 .LBE167-.LBB167
	.byte	0x4
	.uleb128 .LBB174-.LBB167
	.uleb128 .LBE174-.LBB167
	.byte	0
.LLRL31:
	.byte	0x5
	.quad	.LBB169
	.byte	0x4
	.uleb128 .LBB169-.LBB169
	.uleb128 .LBE169-.LBB169
	.byte	0x4
	.uleb128 .LBB172-.LBB169
	.uleb128 .LBE172-.LBB169
	.byte	0
.LLRL34:
	.byte	0x5
	.quad	.LBB183
	.byte	0x4
	.uleb128 .LBB183-.LBB183
	.uleb128 .LBE183-.LBB183
	.byte	0x4
	.uleb128 .LBB195-.LBB183
	.uleb128 .LBE195-.LBB183
	.byte	0x4
	.uleb128 .LBB196-.LBB183
	.uleb128 .LBE196-.LBB183
	.byte	0
.LLRL37:
	.byte	0x5
	.quad	.LBB185
	.byte	0x4
	.uleb128 .LBB185-.LBB185
	.uleb128 .LBE185-.LBB185
	.byte	0x4
	.uleb128 .LBB192-.LBB185
	.uleb128 .LBE192-.LBB185
	.byte	0
.LLRL40:
	.byte	0x5
	.quad	.LBB187
	.byte	0x4
	.uleb128 .LBB187-.LBB187
	.uleb128 .LBE187-.LBB187
	.byte	0x4
	.uleb128 .LBB190-.LBB187
	.uleb128 .LBE190-.LBB187
	.byte	0
.LLRL44:
	.byte	0x5
	.quad	.LBB204
	.byte	0x4
	.uleb128 .LBB204-.LBB204
	.uleb128 .LBE204-.LBB204
	.byte	0x4
	.uleb128 .LBB212-.LBB204
	.uleb128 .LBE212-.LBB204
	.byte	0
.LLRL49:
	.byte	0x5
	.quad	.LBB206
	.byte	0x4
	.uleb128 .LBB206-.LBB206
	.uleb128 .LBE206-.LBB206
	.byte	0x4
	.uleb128 .LBB210-.LBB206
	.uleb128 .LBE210-.LBB206
	.byte	0
.LLRL58:
	.byte	0x5
	.quad	.LBB214
	.byte	0x4
	.uleb128 .LBB214-.LBB214
	.uleb128 .LBE214-.LBB214
	.byte	0x4
	.uleb128 .LBB215-.LBB214
	.uleb128 .LBE215-.LBB214
	.byte	0x4
	.uleb128 .LBB216-.LBB214
	.uleb128 .LBE216-.LBB214
	.byte	0
.LLRL63:
	.byte	0x5
	.quad	.LBB225
	.byte	0x4
	.uleb128 .LBB225-.LBB225
	.uleb128 .LBE225-.LBB225
	.byte	0x4
	.uleb128 .LBB237-.LBB225
	.uleb128 .LBE237-.LBB225
	.byte	0
.LLRL66:
	.byte	0x5
	.quad	.LBB227
	.byte	0x4
	.uleb128 .LBB227-.LBB227
	.uleb128 .LBE227-.LBB227
	.byte	0x4
	.uleb128 .LBB235-.LBB227
	.uleb128 .LBE235-.LBB227
	.byte	0
.LLRL71:
	.byte	0x5
	.quad	.LBB229
	.byte	0x4
	.uleb128 .LBB229-.LBB229
	.uleb128 .LBE229-.LBB229
	.byte	0x4
	.uleb128 .LBB233-.LBB229
	.uleb128 .LBE233-.LBB229
	.byte	0
.LLRL80:
	.byte	0x5
	.quad	.LBB455
	.byte	0x4
	.uleb128 .LBB455-.LBB455
	.uleb128 .LBE455-.LBB455
	.byte	0x4
	.uleb128 .LBB458-.LBB455
	.uleb128 .LBE458-.LBB455
	.byte	0
.LLRL82:
	.byte	0x5
	.quad	.LBB459
	.byte	0x4
	.uleb128 .LBB459-.LBB459
	.uleb128 .LBE459-.LBB459
	.byte	0x4
	.uleb128 .LBB496-.LBB459
	.uleb128 .LBE496-.LBB459
	.byte	0x4
	.uleb128 .LBB497-.LBB459
	.uleb128 .LBE497-.LBB459
	.byte	0x4
	.uleb128 .LBB663-.LBB459
	.uleb128 .LBE663-.LBB459
	.byte	0
.LLRL87:
	.byte	0x5
	.quad	.LBB461
	.byte	0x4
	.uleb128 .LBB461-.LBB461
	.uleb128 .LBE461-.LBB461
	.byte	0x4
	.uleb128 .LBB462-.LBB461
	.uleb128 .LBE462-.LBB461
	.byte	0x4
	.uleb128 .LBB463-.LBB461
	.uleb128 .LBE463-.LBB461
	.byte	0x4
	.uleb128 .LBB464-.LBB461
	.uleb128 .LBE464-.LBB461
	.byte	0x4
	.uleb128 .LBB465-.LBB461
	.uleb128 .LBE465-.LBB461
	.byte	0x4
	.uleb128 .LBB466-.LBB461
	.uleb128 .LBE466-.LBB461
	.byte	0x4
	.uleb128 .LBB467-.LBB461
	.uleb128 .LBE467-.LBB461
	.byte	0
.LLRL89:
	.byte	0x5
	.quad	.LBB471
	.byte	0x4
	.uleb128 .LBB471-.LBB471
	.uleb128 .LBE471-.LBB471
	.byte	0x4
	.uleb128 .LBB662-.LBB471
	.uleb128 .LBE662-.LBB471
	.byte	0
.LLRL92:
	.byte	0x5
	.quad	.LBB474
	.byte	0x4
	.uleb128 .LBB474-.LBB474
	.uleb128 .LBE474-.LBB474
	.byte	0x4
	.uleb128 .LBB494-.LBB474
	.uleb128 .LBE494-.LBB474
	.byte	0x4
	.uleb128 .LBB495-.LBB474
	.uleb128 .LBE495-.LBB474
	.byte	0x4
	.uleb128 .LBB658-.LBB474
	.uleb128 .LBE658-.LBB474
	.byte	0x4
	.uleb128 .LBB659-.LBB474
	.uleb128 .LBE659-.LBB474
	.byte	0x4
	.uleb128 .LBB661-.LBB474
	.uleb128 .LBE661-.LBB474
	.byte	0x4
	.uleb128 .LBB665-.LBB474
	.uleb128 .LBE665-.LBB474
	.byte	0
.LLRL96:
	.byte	0x5
	.quad	.LBB476
	.byte	0x4
	.uleb128 .LBB476-.LBB476
	.uleb128 .LBE476-.LBB476
	.byte	0x4
	.uleb128 .LBB477-.LBB476
	.uleb128 .LBE477-.LBB476
	.byte	0x4
	.uleb128 .LBB485-.LBB476
	.uleb128 .LBE485-.LBB476
	.byte	0x4
	.uleb128 .LBB486-.LBB476
	.uleb128 .LBE486-.LBB476
	.byte	0x4
	.uleb128 .LBB487-.LBB476
	.uleb128 .LBE487-.LBB476
	.byte	0
.LLRL100:
	.byte	0x5
	.quad	.LBB479
	.byte	0x4
	.uleb128 .LBB479-.LBB479
	.uleb128 .LBE479-.LBB479
	.byte	0x4
	.uleb128 .LBB484-.LBB479
	.uleb128 .LBE484-.LBB479
	.byte	0
.LLRL102:
	.byte	0x5
	.quad	.LBB480
	.byte	0x4
	.uleb128 .LBB480-.LBB480
	.uleb128 .LBE480-.LBB480
	.byte	0x4
	.uleb128 .LBB481-.LBB480
	.uleb128 .LBE481-.LBB480
	.byte	0x4
	.uleb128 .LBB482-.LBB480
	.uleb128 .LBE482-.LBB480
	.byte	0x4
	.uleb128 .LBB483-.LBB480
	.uleb128 .LBE483-.LBB480
	.byte	0
.LLRL104:
	.byte	0x5
	.quad	.LBB498
	.byte	0x4
	.uleb128 .LBB498-.LBB498
	.uleb128 .LBE498-.LBB498
	.byte	0x4
	.uleb128 .LBB657-.LBB498
	.uleb128 .LBE657-.LBB498
	.byte	0x4
	.uleb128 .LBB660-.LBB498
	.uleb128 .LBE660-.LBB498
	.byte	0x4
	.uleb128 .LBB664-.LBB498
	.uleb128 .LBE664-.LBB498
	.byte	0x4
	.uleb128 .LBB666-.LBB498
	.uleb128 .LBE666-.LBB498
	.byte	0
.LLRL174:
	.byte	0x5
	.quad	.LBB500
	.byte	0x4
	.uleb128 .LBB500-.LBB500
	.uleb128 .LBE500-.LBB500
	.byte	0x4
	.uleb128 .LBB504-.LBB500
	.uleb128 .LBE504-.LBB500
	.byte	0x4
	.uleb128 .LBB505-.LBB500
	.uleb128 .LBE505-.LBB500
	.byte	0
.LLRL180:
	.byte	0x5
	.quad	.LBB509
	.byte	0x4
	.uleb128 .LBB509-.LBB509
	.uleb128 .LBE509-.LBB509
	.byte	0x4
	.uleb128 .LBB514-.LBB509
	.uleb128 .LBE514-.LBB509
	.byte	0x4
	.uleb128 .LBB515-.LBB509
	.uleb128 .LBE515-.LBB509
	.byte	0x4
	.uleb128 .LBB516-.LBB509
	.uleb128 .LBE516-.LBB509
	.byte	0
.LLRL184:
	.byte	0x5
	.quad	.LBB519
	.byte	0x4
	.uleb128 .LBB519-.LBB519
	.uleb128 .LBE519-.LBB519
	.byte	0x4
	.uleb128 .LBB532-.LBB519
	.uleb128 .LBE532-.LBB519
	.byte	0
.LLRL188:
	.byte	0x5
	.quad	.LBB521
	.byte	0x4
	.uleb128 .LBB521-.LBB521
	.uleb128 .LBE521-.LBB521
	.byte	0x4
	.uleb128 .LBB530-.LBB521
	.uleb128 .LBE530-.LBB521
	.byte	0
.LLRL190:
	.byte	0x5
	.quad	.LBB522
	.byte	0x4
	.uleb128 .LBB522-.LBB522
	.uleb128 .LBE522-.LBB522
	.byte	0x4
	.uleb128 .LBB529-.LBB522
	.uleb128 .LBE529-.LBB522
	.byte	0
.LLRL195:
	.byte	0x5
	.quad	.LBB533
	.byte	0x4
	.uleb128 .LBB533-.LBB533
	.uleb128 .LBE533-.LBB533
	.byte	0x4
	.uleb128 .LBB536-.LBB533
	.uleb128 .LBE536-.LBB533
	.byte	0
.LLRL199:
	.byte	0x5
	.quad	.LBB539
	.byte	0x4
	.uleb128 .LBB539-.LBB539
	.uleb128 .LBE539-.LBB539
	.byte	0x4
	.uleb128 .LBB542-.LBB539
	.uleb128 .LBE542-.LBB539
	.byte	0
.LLRL201:
	.byte	0x5
	.quad	.LBB543
	.byte	0x4
	.uleb128 .LBB543-.LBB543
	.uleb128 .LBE543-.LBB543
	.byte	0x4
	.uleb128 .LBB552-.LBB543
	.uleb128 .LBE552-.LBB543
	.byte	0
.LLRL206:
	.byte	0x5
	.quad	.LBB545
	.byte	0x4
	.uleb128 .LBB545-.LBB545
	.uleb128 .LBE545-.LBB545
	.byte	0x4
	.uleb128 .LBB549-.LBB545
	.uleb128 .LBE549-.LBB545
	.byte	0x4
	.uleb128 .LBB550-.LBB545
	.uleb128 .LBE550-.LBB545
	.byte	0
.LLRL213:
	.byte	0x5
	.quad	.LBB559
	.byte	0x4
	.uleb128 .LBB559-.LBB559
	.uleb128 .LBE559-.LBB559
	.byte	0x4
	.uleb128 .LBB562-.LBB559
	.uleb128 .LBE562-.LBB559
	.byte	0
.LLRL215:
	.byte	0x5
	.quad	.LBB563
	.byte	0x4
	.uleb128 .LBB563-.LBB563
	.uleb128 .LBE563-.LBB563
	.byte	0x4
	.uleb128 .LBB576-.LBB563
	.uleb128 .LBE576-.LBB563
	.byte	0
.LLRL220:
	.byte	0x5
	.quad	.LBB565
	.byte	0x4
	.uleb128 .LBB565-.LBB565
	.uleb128 .LBE565-.LBB565
	.byte	0x4
	.uleb128 .LBB572-.LBB565
	.uleb128 .LBE572-.LBB565
	.byte	0
.LLRL231:
	.byte	0x5
	.quad	.LBB577
	.byte	0x4
	.uleb128 .LBB577-.LBB577
	.uleb128 .LBE577-.LBB577
	.byte	0x4
	.uleb128 .LBB580-.LBB577
	.uleb128 .LBE580-.LBB577
	.byte	0
.LLRL235:
	.byte	0x5
	.quad	.LBB581
	.byte	0x4
	.uleb128 .LBB581-.LBB581
	.uleb128 .LBE581-.LBB581
	.byte	0x4
	.uleb128 .LBB585-.LBB581
	.uleb128 .LBE585-.LBB581
	.byte	0x4
	.uleb128 .LBB586-.LBB581
	.uleb128 .LBE586-.LBB581
	.byte	0
.LLRL239:
	.byte	0x5
	.quad	.LBB589
	.byte	0x4
	.uleb128 .LBB589-.LBB589
	.uleb128 .LBE589-.LBB589
	.byte	0x4
	.uleb128 .LBB592-.LBB589
	.uleb128 .LBE592-.LBB589
	.byte	0
.LLRL241:
	.byte	0x5
	.quad	.LBB593
	.byte	0x4
	.uleb128 .LBB593-.LBB593
	.uleb128 .LBE593-.LBB593
	.byte	0x4
	.uleb128 .LBB596-.LBB593
	.uleb128 .LBE596-.LBB593
	.byte	0
.LLRL246:
	.byte	0x5
	.quad	.LBB597
	.byte	0x4
	.uleb128 .LBB597-.LBB597
	.uleb128 .LBE597-.LBB597
	.byte	0x4
	.uleb128 .LBB600-.LBB597
	.uleb128 .LBE600-.LBB597
	.byte	0
.LLRL248:
	.byte	0x5
	.quad	.LBB601
	.byte	0x4
	.uleb128 .LBB601-.LBB601
	.uleb128 .LBE601-.LBB601
	.byte	0x4
	.uleb128 .LBB629-.LBB601
	.uleb128 .LBE629-.LBB601
	.byte	0
.LLRL252:
	.byte	0x5
	.quad	.LBB603
	.byte	0x4
	.uleb128 .LBB603-.LBB603
	.uleb128 .LBE603-.LBB603
	.byte	0x4
	.uleb128 .LBB610-.LBB603
	.uleb128 .LBE610-.LBB603
	.byte	0
.LLRL261:
	.byte	0x5
	.quad	.LBB614
	.byte	0x4
	.uleb128 .LBB614-.LBB614
	.uleb128 .LBE614-.LBB614
	.byte	0x4
	.uleb128 .LBB624-.LBB614
	.uleb128 .LBE624-.LBB614
	.byte	0
.LLRL264:
	.byte	0x5
	.quad	.LBB615
	.byte	0x4
	.uleb128 .LBB615-.LBB615
	.uleb128 .LBE615-.LBB615
	.byte	0x4
	.uleb128 .LBB622-.LBB615
	.uleb128 .LBE622-.LBB615
	.byte	0x4
	.uleb128 .LBB623-.LBB615
	.uleb128 .LBE623-.LBB615
	.byte	0
.LLRL267:
	.byte	0x5
	.quad	.LBB625
	.byte	0x4
	.uleb128 .LBB625-.LBB625
	.uleb128 .LBE625-.LBB625
	.byte	0x4
	.uleb128 .LBB628-.LBB625
	.uleb128 .LBE628-.LBB625
	.byte	0
.LLRL271:
	.byte	0x5
	.quad	.LBB630
	.byte	0x4
	.uleb128 .LBB630-.LBB630
	.uleb128 .LBE630-.LBB630
	.byte	0x4
	.uleb128 .LBB633-.LBB630
	.uleb128 .LBE633-.LBB630
	.byte	0
.LLRL273:
	.byte	0x5
	.quad	.LBB634
	.byte	0x4
	.uleb128 .LBB634-.LBB634
	.uleb128 .LBE634-.LBB634
	.byte	0x4
	.uleb128 .LBB648-.LBB634
	.uleb128 .LBE648-.LBB634
	.byte	0
.LLRL278:
	.byte	0x5
	.quad	.LBB636
	.byte	0x4
	.uleb128 .LBB636-.LBB636
	.uleb128 .LBE636-.LBB636
	.byte	0x4
	.uleb128 .LBB646-.LBB636
	.uleb128 .LBE646-.LBB636
	.byte	0
.LLRL281:
	.byte	0x5
	.quad	.LBB637
	.byte	0x4
	.uleb128 .LBB637-.LBB637
	.uleb128 .LBE637-.LBB637
	.byte	0x4
	.uleb128 .LBB644-.LBB637
	.uleb128 .LBE644-.LBB637
	.byte	0x4
	.uleb128 .LBB645-.LBB637
	.uleb128 .LBE645-.LBB637
	.byte	0
.LLRL284:
	.byte	0x5
	.quad	.LBB649
	.byte	0x4
	.uleb128 .LBB649-.LBB649
	.uleb128 .LBE649-.LBB649
	.byte	0x4
	.uleb128 .LBB652-.LBB649
	.uleb128 .LBE652-.LBB649
	.byte	0
.LLRL288:
	.byte	0x7
	.quad	.Ltext0
	.uleb128 .Letext0-.Ltext0
	.byte	0x7
	.quad	.LFB7032
	.uleb128 .LFE7032-.LFB7032
	.byte	0
.Ldebug_ranges3:
	.section	.debug_line,"dr"
.Ldebug_line0:
	.section	.debug_str,"dr"
.LASF3:
	.ascii "allocation\0"
.LASF2:
	.ascii "HighPart\0"
	.section	.debug_line_str,"dr"
.LASF1:
	.ascii "D:\\ccl\0"
.LASF0:
	.ascii "D:\\ccl\\docs\\evidence\\s3\\assembly-01\\cold.c\0"
	.def	__main;	.scl	2;	.type	32;	.endef
	.ident	"GCC: (MinGW-W64 x86_64-ucrt-posix-seh, built by Brecht Sanders, r2) 14.2.0"
	.def	snprintf;	.scl	2;	.type	32;	.endef
	.def	strlen;	.scl	2;	.type	32;	.endef
	.def	malloc;	.scl	2;	.type	32;	.endef
	.def	calloc;	.scl	2;	.type	32;	.endef
	.def	free;	.scl	2;	.type	32;	.endef
	.def	memset;	.scl	2;	.type	32;	.endef
	.def	memcpy;	.scl	2;	.type	32;	.endef
	.def	strtoull;	.scl	2;	.type	32;	.endef
	.def	strcmp;	.scl	2;	.type	32;	.endef
	.def	fesetround;	.scl	2;	.type	32;	.endef
	.def	printf;	.scl	2;	.type	32;	.endef
	.def	putchar;	.scl	2;	.type	32;	.endef
	.def	fwrite;	.scl	2;	.type	32;	.endef
	.def	putchar;	.scl	2;	.type	32;	.endef
	.def	puts;	.scl	2;	.type	32;	.endef
