import sys; sys.path.insert(0,'scripts')
import note088_reference as M
i,n=int(sys.argv[1]),int(sys.argv[2]); L=[m for m in M.MUTANTS if m[1]=='librarian']; O=[m for m in M.MUTANTS if m[1]!='librarian']
M.MUTANTS=L[i::n]+O[i::n]
try: M.mutants()
finally:
    import shutil; shutil.rmtree(M.SCRATCH, ignore_errors=True)
