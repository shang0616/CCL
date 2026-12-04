; MANUAL LLVM IR PROBE. Not emitted by the CCL frontend or Core IR lowerer.
; Configuration: signed i64 checked addition; failure does not publish *out.
target triple = "x86_64-w64-windows-gnu"
declare { i64, i1 } @llvm.sadd.with.overflow.i64(i64, i64)
define i32 @probe_checked_add(i64 %a, i64 %b, ptr %out) {
entry:
  %pair = call { i64, i1 } @llvm.sadd.with.overflow.i64(i64 %a, i64 %b)
  %bad = extractvalue { i64, i1 } %pair, 1
  br i1 %bad, label %failure, label %success
failure:
  ret i32 1
success:
  %value = extractvalue { i64, i1 } %pair, 0
  store i64 %value, ptr %out, align 8
  ret i32 0
}
