	.file	"probe.c"
	.text
	.p2align 4
	.def	reduce;	.scl	3;	.type	32;	.endef
	.seh_proc	reduce
reduce:
	pushq	%r12
	.seh_pushreg	%r12
	pushq	%rbp
	.seh_pushreg	%rbp
	pushq	%rdi
	.seh_pushreg	%rdi
	pushq	%rsi
	.seh_pushreg	%rsi
	pushq	%rbx
	.seh_pushreg	%rbx
	subq	$48, %rsp
	.seh_stackalloc	48
	.seh_endprologue
	xorl	%ebx, %ebx
	movq	%rcx, %rdi
	movq	%rdx, %rsi
	movq	%r8, %r12
	xorl	%ecx, %ecx
	movq	$0, 40(%rsp)
	leaq	40(%rsp), %rbp
	testq	%rdx, %rdx
	jne	.L2
	jmp	.L10
	.p2align 4,,10
	.p2align 3
.L11:
	movq	40(%rsp), %rcx
	addq	$1, %rbx
	movq	%rcx, %rax
	cmpq	%rbx, %rsi
	je	.L4
.L2:
	movq	(%rdi,%rbx,8), %rdx
	movq	%rbp, %r8
	call	probe_checked_add
	testl	%eax, %eax
	je	.L11
	movl	$1, %eax
	jmp	.L1
.L10:
	xorl	%eax, %eax
.L4:
	movq	%rax, (%r12)
	xorl	%eax, %eax
.L1:
	addq	$48, %rsp
	popq	%rbx
	popq	%rsi
	popq	%rdi
	popq	%rbp
	popq	%r12
	ret
	.seh_endproc
	.section .rdata,"dr"
.LC0:
	.ascii "false\0"
.LC1:
	.ascii "true\0"
	.align 8
.LC12:
	.ascii "{\"manual_ir\":true,\"array_contiguous\":%s,\"mapped\":[%lld,%lld,%lld,%lld],\"filtered_reduce\":%lld,\"checked_errors\":%s,\"strict_fp\":%s,\"passed\":%s}\12\0"
	.section	.text.startup,"x"
	.p2align 4
	.globl	main
	.def	main;	.scl	2;	.type	32;	.endef
	.seh_proc	main
main:
	pushq	%r14
	.seh_pushreg	%r14
	pushq	%r13
	.seh_pushreg	%r13
	pushq	%r12
	.seh_pushreg	%r12
	pushq	%rbp
	.seh_pushreg	%rbp
	pushq	%rdi
	.seh_pushreg	%rdi
	pushq	%rsi
	.seh_pushreg	%rsi
	pushq	%rbx
	.seh_pushreg	%rbx
	subq	$336, %rsp
	.seh_stackalloc	336
	movaps	%xmm6, 304(%rsp)
	.seh_savexmm	%xmm6, 304
	movaps	%xmm7, 320(%rsp)
	.seh_savexmm	%xmm7, 320
	.seh_endprologue
	call	__main
	xorl	%ecx, %ecx
	call	fesetround
	movl	%eax, %esi
	movl	$1, %eax
	testl	%esi, %esi
	je	.L36
.L12:
	movaps	304(%rsp), %xmm6
	movaps	320(%rsp), %xmm7
	addq	$336, %rsp
	popq	%rbx
	popq	%rsi
	popq	%rdi
	popq	%rbp
	popq	%r12
	popq	%r13
	popq	%r14
	ret
.L36:
	movl	$32, %ecx
	call	malloc
	movq	%rax, %rdi
	testq	%rax, %rax
	je	.L27
	movdqa	.LC2(%rip), %xmm0
	movq	%rax, %r14
	xorl	%ebp, %ebp
	leaq	240(%rsp), %rbx
	leaq	272(%rsp), %r12
	movups	%xmm0, (%rax)
	movdqa	.LC3(%rip), %xmm0
	movups	%xmm0, 16(%rax)
.L17:
	xorl	%r13d, %r13d
	imulq	$2, (%r14), %rcx
	movq	%rbx, %r8
	movl	$1, %edx
	seto	%r13b
	call	probe_checked_add
	orl	%r13d, %eax
	orl	%eax, %esi
	movq	(%rbx), %rax
	cmpq	$3, %rax
	jle	.L16
	movq	%rax, 272(%rsp,%rbp,8)
	addq	$1, %rbp
.L16:
	addq	$8, %rbx
	addq	$8, %r14
	cmpq	%rbx, %r12
	jne	.L17
	xorl	%eax, %eax
	movq	%rbp, %rdx
	leaq	80(%rsp), %r8
	movq	%r12, %rcx
	movq	%rax, 80(%rsp)
	movl	$1, %ebx
	movq	$17, 88(%rsp)
	call	reduce
	movq	80(%rsp), %rbp
	testl	%eax, %eax
	jne	.L18
	xorl	%ebx, %ebx
	cmpq	$12, %rbp
	setne	%bl
.L18:
	leaq	88(%rsp), %r12
	movl	$1, %edx
	movabsq	$9223372036854775807, %rcx
	movl	$1, %r13d
	movq	%r12, %r8
	call	probe_checked_add
	subl	$1, %eax
	jne	.L19
	xorl	%r13d, %r13d
	cmpq	$17, 88(%rsp)
	setne	%r13b
.L19:
	movl	$1, %ecx
	orq	$-1, %rdx
	movq	%r12, %r8
	salq	$63, %rcx
	call	probe_checked_add
	cmpq	$17, 88(%rsp)
	movdqa	.LC4(%rip), %xmm0
	movq	%r12, %r8
	movl	%eax, %ecx
	setne	%al
	setne	%dl
	movzbl	%al, %eax
	movaps	%xmm0, 160(%rsp)
	orl	%esi, %eax
	orl	%ebx, %eax
	orl	%r13d, %eax
	subl	$1, %ecx
	leaq	160(%rsp), %rcx
	setne	%bl
	orl	%edx, %ebx
	movl	$2, %edx
	movzbl	%bl, %ebx
	orl	%eax, %ebx
	call	reduce
	movl	%eax, %edx
	movl	$1, %eax
	subl	$1, %edx
	jne	.L20
	xorl	%eax, %eax
	cmpq	$17, 88(%rsp)
	setne	%al
.L20:
	movq	.LC6(%rip), %rsi
	movl	$1023, %ecx
	pxor	%xmm2, %xmm2
	orl	%ebx, %eax
	movapd	.LC5(%rip), %xmm0
	salq	$52, %rcx
	movabsq	$4846369599423283200, %rdx
	movq	%rsi, 224(%rsp)
	movabsq	$-4377002437431492608, %rsi
	movq	%rdx, 176(%rsp)
	movaps	%xmm0, 208(%rsp)
	movq	%rcx, 184(%rsp)
	movq	%rsi, 192(%rsp)
	movsd	%xmm2, 96(%rsp)
	movsd	176(%rsp), %xmm0
	movsd	96(%rsp), %xmm1
	addsd	%xmm1, %xmm0
	movsd	%xmm0, 96(%rsp)
	movsd	184(%rsp), %xmm1
	movsd	96(%rsp), %xmm0
	addsd	%xmm1, %xmm0
	movsd	%xmm0, 96(%rsp)
	movsd	192(%rsp), %xmm0
	movsd	96(%rsp), %xmm1
	addsd	%xmm1, %xmm0
	movsd	%xmm0, 96(%rsp)
	movsd	.LC8(%rip), %xmm0
	movsd	%xmm0, 104(%rsp)
	movsd	.LC9(%rip), %xmm0
	movsd	%xmm0, 112(%rsp)
	movsd	104(%rsp), %xmm0
	movsd	112(%rsp), %xmm1
	mulsd	%xmm1, %xmm0
	movsd	.LC10(%rip), %xmm1
	movsd	%xmm0, 120(%rsp)
	movsd	120(%rsp), %xmm0
	subsd	%xmm1, %xmm0
	movsd	%xmm0, 128(%rsp)
	movsd	.LC11(%rip), %xmm0
	movsd	%xmm0, 136(%rsp)
	movsd	%xmm1, 144(%rsp)
	movsd	%xmm2, 152(%rsp)
	movsd	136(%rsp), %xmm1
	movsd	144(%rsp), %xmm6
	movsd	144(%rsp), %xmm5
	movsd	152(%rsp), %xmm7
	movsd	152(%rsp), %xmm0
	movsd	152(%rsp), %xmm4
	movsd	96(%rsp), %xmm3
	ucomisd	%xmm2, %xmm3
	jp	.L21
	jne	.L21
	movsd	128(%rsp), %xmm3
	ucomisd	%xmm2, %xmm3
	jp	.L21
	jne	.L21
	mulsd	%xmm6, %xmm1
	movq	%xmm1, %rdx
	shrq	$32, %rdx
	testl	%edx, %edx
	jns	.L21
	divsd	%xmm7, %xmm5
	movq	%xmm5, %rdx
	movq	%rdx, %rcx
	shrq	$32, %rcx
	movl	%ecx, %r8d
	andl	$2146435072, %ecx
	andl	$1048575, %r8d
	cmpl	$2146435072, %ecx
	setne	%r9b
	orl	%edx, %r8d
	setne	%dl
	orb	%dl, %r9b
	jne	.L21
	orl	%ecx, %r8d
	je	.L21
	divsd	%xmm4, %xmm0
	movq	%xmm0, %r8
	movl	%r8d, %edx
	movq	%r8, %rcx
	negl	%edx
	shrq	$32, %rcx
	orl	%r8d, %edx
	andl	$2147483647, %ecx
	shrl	$31, %edx
	orl	%ecx, %edx
	movl	$2146435072, %ecx
	subl	%edx, %ecx
	movl	%ecx, %edx
	shrl	$31, %edx
	ucomisd	%xmm0, %xmm0
	setp	%cl
	andl	%ecx, %edx
	movl	%edx, %ebx
	xorl	$1, %ebx
	movzbl	%bl, %ebx
	orl	%eax, %ebx
	jne	.L37
	leaq	.LC1(%rip), %rax
	movq	%rax, %rdx
	movq	%rax, %rcx
	jmp	.L25
.L21:
	orl	$1, %eax
	leaq	.LC1(%rip), %rdx
	movl	%eax, %ebx
	leaq	.LC0(%rip), %rax
	movq	%rax, %rcx
.L25:
	movq	%rax, 72(%rsp)
	movq	248(%rsp), %r9
	movq	%rax, 56(%rsp)
	movq	264(%rsp), %rax
	movq	%rcx, 64(%rsp)
	movq	240(%rsp), %r8
	leaq	.LC12(%rip), %rcx
	movq	%rax, 40(%rsp)
	movq	256(%rsp), %rax
	movq	%rbp, 48(%rsp)
	movq	%rax, 32(%rsp)
	call	printf
	movq	%rdi, %rcx
	call	free
	xorl	%eax, %eax
	testl	%ebx, %ebx
	setne	%al
	jmp	.L12
.L27:
	movl	$2, %eax
	jmp	.L12
.L37:
	leaq	.LC0(%rip), %rax
	testb	%dl, %dl
	je	.L32
	leaq	.LC1(%rip), %rdx
	movq	%rdx, %rcx
	jmp	.L25
.L32:
	movq	%rax, %rcx
	leaq	.LC1(%rip), %rdx
	jmp	.L25
	.seh_endproc
	.section .rdata,"dr"
	.align 16
.LC2:
	.quad	0
	.quad	1
	.align 16
.LC3:
	.quad	2
	.quad	3
	.align 16
.LC4:
	.quad	9223372036854775807
	.quad	1
	.align 16
.LC5:
	.long	937459712
	.long	1128383353
	.long	0
	.long	1072693248
	.align 8
.LC6:
	.long	937459712
	.long	-1019100295
	.align 8
.LC8:
	.long	1
	.long	1072693248
	.align 8
.LC9:
	.long	-2
	.long	1072693247
	.set	.LC10,.LC5+8
	.align 8
.LC11:
	.long	0
	.long	-2147483648
	.def	__main;	.scl	2;	.type	32;	.endef
	.ident	"GCC: (MinGW-W64 x86_64-ucrt-posix-seh, built by Brecht Sanders, r2) 14.2.0"
	.def	probe_checked_add;	.scl	2;	.type	32;	.endef
	.def	fesetround;	.scl	2;	.type	32;	.endef
	.def	malloc;	.scl	2;	.type	32;	.endef
	.def	printf;	.scl	2;	.type	32;	.endef
	.def	free;	.scl	2;	.type	32;	.endef
