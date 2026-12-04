"""Identical S1 task generator; this iteration measures task 1 only."""
def source_text(task,n):
    if task==0: body=f'    let data = 0..{n}\n    print(sum(data))\n'
    elif task==2: body=f'    let data = 0..{n}\n    let copy = clone(data)\n    print(sum(copy))\n    print(sum(data))\n'
    else: body=f'''    let data = 0..{n}
    var mapped = clone(data)
    for i in 0..len(mapped):
        let value = mapped[i] * 2 + 1
        set(mut mapped, i, value)
    var filtered = 0..{n}
    var count = 0
    for i in 0..len(mapped):
        let value = mapped[i]
        if value % 3 == 0:
            set(mut filtered, count, value)
            count = count + 1
    var total = 0
    for i in 0..count:
        total = total + filtered[i]
    print(total)
    print(count)
'''
    return '#!ccl locale=en\nfn main():\n'+body

