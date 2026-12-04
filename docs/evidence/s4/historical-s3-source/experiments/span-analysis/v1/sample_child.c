/* Windows x64, own-child instruction-pointer sampling. Not a CCL runtime.
 * No target instrumentation, debugger attachment, privileged ETW or clock-policy
 * changes. Every successful suspension is paired with an immediate resume.
 * Samples are wall-time observations, not hardware CPU-cycle/retirement samples.
 */
#define _WIN32_WINNT 0x0A00
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <tlhelp32.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

#ifndef CREATE_WAITABLE_TIMER_HIGH_RESOLUTION
#define CREATE_WAITABLE_TIMER_HIGH_RESOLUTION 0x00000002
#endif
typedef struct { uint64_t ip; double at_us, pause_us; } Sample;
typedef struct { const char *stage; DWORD error,thread_exit; } ContextError;
static Sample samples[4096];
static ContextError context_failures[16];static unsigned failure_count=0;
static void context_error(const char *stage,DWORD error,HANDLE thread) {
    DWORD exit=STILL_ACTIVE;GetExitCodeThread(thread,&exit);
    if(failure_count<16)context_failures[failure_count++]=(ContextError){stage,error,exit};
}
static LARGE_INTEGER frequency;
static double now_us(void) { LARGE_INTEGER t; QueryPerformanceCounter(&t); return (double)t.QuadPart*1e6/(double)frequency.QuadPart; }
static uint32_t random_next(uint32_t *state) { *state^=*state<<13; *state^=*state>>17; *state^=*state<<5; return *state; }
static uint64_t ticks(FILETIME t) { return ((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime; }
static int error_result(const char *where, DWORD error) {
    printf("{\"helper_error\":\"%s\",\"win32_error\":%lu}\n",where,(unsigned long)error); return 2;
}
static void image_base(DWORD pid,const wchar_t *path,uint64_t *base,DWORD *size) {
    HANDLE snapshot=CreateToolhelp32Snapshot(TH32CS_SNAPMODULE|TH32CS_SNAPMODULE32,pid);
    if(snapshot==INVALID_HANDLE_VALUE)return;
    MODULEENTRY32W module={0};module.dwSize=sizeof(module);
    if(Module32FirstW(snapshot,&module)) do {
        if(!_wcsicmp(module.szExePath,path)) { *base=(uint64_t)(uintptr_t)module.modBaseAddr;*size=module.modBaseSize;break; }
    } while(Module32NextW(snapshot,&module));
    CloseHandle(snapshot);
}

int wmain(int argc,wchar_t **argv) {
    if(argc!=10)return error_result("usage: exe stdout stderr sample seed interval_us timeout_ms events steps",ERROR_INVALID_PARAMETER);
    unsigned sampling=wcstoul(argv[4],NULL,10);uint32_t rng=(uint32_t)wcstoul(argv[5],NULL,10);if(!rng)rng=1;
    unsigned interval=wcstoul(argv[6],NULL,10),timeout=wcstoul(argv[7],NULL,10),events=wcstoul(argv[8],NULL,10);
    unsigned long long steps=wcstoull(argv[9],NULL,10);
    if(sampling>2 || events>1 || interval<1000 || interval>1000000 || timeout<1 || timeout>30000)return error_result("invalid options",ERROR_INVALID_PARAMETER);
    QueryPerformanceFrequency(&frequency);
    wchar_t path[32768],command[32768];
    if(!GetFullPathNameW(argv[1],32768,path,NULL))return error_result("full path",GetLastError());
    if(swprintf(command,32768,L"\"%ls\" --steps %llu --events %u",path,steps,events)<0)return error_result("command length",ERROR_INVALID_PARAMETER);
    SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
    HANDLE out=CreateFileW(argv[2],GENERIC_WRITE,FILE_SHARE_READ,&sa,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,NULL);
    if(out==INVALID_HANDLE_VALUE)return error_result("stdout CREATE_NEW",GetLastError());
    HANDLE err=CreateFileW(argv[3],GENERIC_WRITE,FILE_SHARE_READ,&sa,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,NULL);
    if(err==INVALID_HANDLE_VALUE) { DWORD e=GetLastError();CloseHandle(out);return error_result("stderr CREATE_NEW",e); }
    HANDLE input=CreateFileW(L"NUL",GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE,&sa,OPEN_EXISTING,0,NULL);
    if(input==INVALID_HANDLE_VALUE) { DWORD e=GetLastError();CloseHandle(out);CloseHandle(err);return error_result("stdin",e); }
    SIZE_T attribute_size=0;InitializeProcThreadAttributeList(NULL,1,0,&attribute_size);
    LPPROC_THREAD_ATTRIBUTE_LIST attributes=malloc(attribute_size);
    if(!attributes || !InitializeProcThreadAttributeList(attributes,1,0,&attribute_size)) {
        DWORD e=GetLastError();free(attributes);CloseHandle(out);CloseHandle(err);CloseHandle(input);return error_result("attribute list",e);
    }
    HANDLE inherited[3]={out,err,input};
    if(!UpdateProcThreadAttribute(attributes,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,inherited,sizeof(inherited),NULL,NULL)) {
        DWORD e=GetLastError();DeleteProcThreadAttributeList(attributes);free(attributes);CloseHandle(out);CloseHandle(err);CloseHandle(input);return error_result("inherited handles",e);
    }
    STARTUPINFOEXW startup={0};startup.StartupInfo.cb=sizeof(startup);startup.StartupInfo.dwFlags=STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdOutput=out;startup.StartupInfo.hStdError=err;startup.StartupInfo.hStdInput=input;startup.lpAttributeList=attributes;
    PROCESS_INFORMATION child={0};double created=now_us();
    BOOL launched=CreateProcessW(path,command,NULL,NULL,TRUE,CREATE_NO_WINDOW|CREATE_SUSPENDED|EXTENDED_STARTUPINFO_PRESENT,NULL,NULL,&startup.StartupInfo,&child);
    DWORD launch_error=GetLastError();double creation_us=now_us()-created;
    DeleteProcThreadAttributeList(attributes);free(attributes);CloseHandle(out);CloseHandle(err);CloseHandle(input);
    if(!launched)return error_result("CreateProcess",launch_error);
    HANDLE timer=CreateWaitableTimerExW(NULL,NULL,CREATE_WAITABLE_TIMER_HIGH_RESOLUTION,TIMER_ALL_ACCESS);
    if(!timer) { DWORD e=GetLastError();TerminateProcess(child.hProcess,3);WaitForSingleObject(child.hProcess,5000);CloseHandle(child.hThread);CloseHandle(child.hProcess);return error_result("high resolution timer",e); }
    double start=now_us(),pause_total=0,pause_max=0,map_us=0;uint64_t base=0;DWORD image_size=0;
    unsigned count=0,attempts=0,context_errors=0,resume_errors=0,map_queries=0;BOOL timed_out=FALSE,truncated=FALSE;
    ResumeThread(child.hThread);
    if(!sampling) {
        if(WaitForSingleObject(child.hProcess,timeout)==WAIT_TIMEOUT) { timed_out=TRUE;TerminateProcess(child.hProcess,3);WaitForSingleObject(child.hProcess,5000); }
    } else {
        BOOL first=TRUE;
        for(;;) {
            double left=(double)timeout*1000-(now_us()-start);
            if(left<=0) { timed_out=TRUE;TerminateProcess(child.hProcess,3);WaitForSingleObject(child.hProcess,5000);break; }
            unsigned delay=first ? random_next(&rng)%interval : interval/2+random_next(&rng)%interval;
            first=FALSE;LARGE_INTEGER due;due.QuadPart=-(LONGLONG)(delay ? delay : 1)*10;
            if(!SetWaitableTimer(timer,&due,0,NULL,NULL,FALSE)) { timed_out=TRUE;TerminateProcess(child.hProcess,3);WaitForSingleObject(child.hProcess,5000);break; }
            HANDLE waits[2]={child.hProcess,timer};DWORD waited=WaitForMultipleObjects(2,waits,FALSE,(DWORD)(left/1000)+1);
            if(waited==WAIT_OBJECT_0)break;
            if(waited!=WAIT_OBJECT_0+1) { timed_out=TRUE;TerminateProcess(child.hProcess,3);WaitForSingleObject(child.hProcess,5000);break; }
            if(!base) { double before=now_us();image_base(child.dwProcessId,path,&base,&image_size);map_us+=now_us()-before;++map_queries; }
            if(sampling==2)continue; /* Timer/module-query calibration; no suspension. */
            double before=now_us();DWORD previous=SuspendThread(child.hThread);++attempts;
            if(previous==(DWORD)-1) { DWORD e=GetLastError();++context_errors;context_error("SuspendThread",e,child.hThread);continue; }
            CONTEXT context={0};context.ContextFlags=CONTEXT_CONTROL;
            BOOL got=GetThreadContext(child.hThread,&context);DWORD get_error=got?0:GetLastError();DWORD resumed=ResumeThread(child.hThread);
            double duration=now_us()-before;pause_total+=duration;if(duration>pause_max)pause_max=duration;
            if(resumed==(DWORD)-1) { ++resume_errors;TerminateProcess(child.hProcess,3);WaitForSingleObject(child.hProcess,5000);break; }
            if(!got) { ++context_errors;context_error("GetThreadContext",get_error,child.hThread);continue; }
            if(count<4096)samples[count++]=(Sample){context.Rip,before-start,duration};else truncated=TRUE;
        }
    }
    double wall=now_us()-start;DWORD exit_code=0;GetExitCodeProcess(child.hProcess,&exit_code);
    FILETIME ct={0},et={0},kt={0},ut={0};GetProcessTimes(child.hProcess,&ct,&et,&kt,&ut);
    ULONG64 cycles=0;QueryProcessCycleTime(child.hProcess,&cycles);
    CloseHandle(timer);CloseHandle(child.hThread);CloseHandle(child.hProcess);
    printf("{\"child_exit\":%lu,\"timed_out\":%s,\"sampling\":%u,\"interval_us\":%u,\"creation_us\":%.3f,\"execution_wall_us\":%.3f,\"pause_total_us\":%.3f,\"pause_max_us\":%.3f,\"map_query_us\":%.3f,\"map_queries\":%u,\"image_base\":\"0x%" PRIx64 "\",\"image_size\":%lu,\"context_errors\":%u,\"resume_errors\":%u,\"attempts\":%u,\"truncated\":%s,\"process_kernel_100ns\":%" PRIu64 ",\"process_user_100ns\":%" PRIu64 ",\"process_cycles\":%" PRIu64 ",\"samples\":[",(unsigned long)exit_code,timed_out?"true":"false",sampling,interval,creation_us,wall,pause_total,pause_max,map_us,map_queries,base,(unsigned long)image_size,context_errors,resume_errors,attempts,truncated?"true":"false",ticks(kt),ticks(ut),(uint64_t)cycles);
    for(unsigned i=0;i<count;++i)printf("%s{\"ip\":\"0x%" PRIx64 "\",\"at_us\":%.3f,\"pause_us\":%.3f}",i?",":"",samples[i].ip,samples[i].at_us,samples[i].pause_us);
    printf("],\"context_failure_details\":[");
    for(unsigned i=0;i<failure_count;++i)printf("%s{\"stage\":\"%s\",\"win32_error\":%lu,\"thread_exit\":%lu}",i?",":"",context_failures[i].stage,(unsigned long)context_failures[i].error,(unsigned long)context_failures[i].thread_exit);
    printf("]}\n");return timed_out || resume_errors ? 3 : 0;
}
