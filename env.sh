# GCC
export GCC_DIR=/usr
export GCC_DIR2=$GCC_DIR
export CC=$GCC_DIR2/bin/gcc
export CXX=$GCC_DIR2/bin/g++
export C_INCLUDE_PATH=$GCC_DIR/include
export CPLUS_INCLUDE_PATH=$GCC_DIR/include
export LD_LIBRARY_PATH=$GCC_DIR2/lib64:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=$GCC_DIR2/lib:$LD_LIBRARY_PATH
export LIBRARY_PATH=$GCC_DIR2/lib64
export LIBRARY_PATH=$GCC_DIR2/lib:$LIBRARY_PATH
export PATH=$GCC_DIR2/bin:$PATH

export CPATH=/usr/include/x86_64-linux-gnu
export LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LIBRARY_PATH

# used in Makefiles
export BENDER="bender"
export MORTY="morty"
export SV2V="sv2v"
export SVASE="svase"
export OPENROAD="openroad"
export YOSYS="yosys"
export PYTHON3="python"
