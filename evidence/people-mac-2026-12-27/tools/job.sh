#!/bin/zsh
# job.sh DIR NAME < js   (waits for the answer)
rm -f $1/$2.out; cat > $1/$2.x; mv $1/$2.x $1/$2.job; for i in {1..550}; do [ -f $1/$2.out ] && { head -c ${MAXC:-6000} $1/$2.out; echo; exit 0; }; sleep .2; done; echo TIMEOUT
