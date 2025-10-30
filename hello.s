	.intel_syntax noprefix
	.section .data
__strlit21:
	.byte 72,101,108,108,111,44,32,87,111,114,108,100,33,10,0

	.section .text
	.global main
main:
	push rbp
	mov rbp, rsp
	sub rsp, 0
	// ADDROF
	lea rax, [printf]
	// ADDROF
	lea rdi, [__strlit21]
	// SET
	// CALL
	call rax
	// RETURN
	mov eax, 0
	mov rsp, rbp
	pop rbp
	ret
	.section	.note.GNU-stack,"",@progbits
	.att_syntax noprefix
