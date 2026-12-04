/* Measurement apparatus only. ccl_profile_entry is the existing generated main,
 * renamed at COFF symbol level. Its text sections are not recompiled or patched.
 * Each call creates its own Context and retains all IR/resource checks/cleanup.
 * This host repetition is not a CCL language feature or a compiler optimization.
 */
#ifndef CCL_PROFILE_REPEATS
#error CCL_PROFILE_REPEATS must be explicitly supplied
#endif
extern int ccl_profile_entry(int argc,char **argv);
int main(int argc,char **argv) {
    for(unsigned i=0;i<CCL_PROFILE_REPEATS;++i) {
        int result=ccl_profile_entry(argc,argv);
        if(result)return result;
    }
    return 0;
}
