import mmap, sys
path, needle, before, after, limit = sys.argv[1], sys.argv[2].encode(), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
with open(path, 'rb') as f:
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    pos = 0; n = 0
    while n < limit:
        i = m.find(needle, pos)
        if i < 0: break
        s = m[max(0, i-before): i+len(needle)+after]
        print(f"@@ {i}"); print(s.decode('utf-8', 'replace').replace('\n', ' ')); print()
        pos = i + 1; n += 1
    print("hits shown:", n)
