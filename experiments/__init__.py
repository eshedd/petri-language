# Experiments parallelize with one process per core. Pin numerical libraries
# to one thread each, before numpy is imported: otherwise every worker
# spawns a BLAS thread pool and tiny matrix products slow down ~100x from
# oversubscription.
import os

for _var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ.setdefault(_var, '1')
