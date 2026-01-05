#!/bin/bash
echo "Testando cada sort 10 vezes..."
for sort in sort1 sort2 sort3; do
    echo ""
    echo "=== $sort ==="
    for input in sorted50000.txt reversed50000.txt random50000.txt; do
        echo -n "$input: "
        total=0
        for i in {1..10}; do
            start=$(date +%s%N)
            ./$sort $input > /dev/null 2>&1
            end=$(date +%s%N)
            duration=$((end - start))
            total=$((total + duration))
        done
        avg=$((total / 10))
        echo "${avg}ns avg"
    done
done
