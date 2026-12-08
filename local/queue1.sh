set -o pipefail
for spec in \
  "dec-t05 --generate-only adapter --adapter v2-baseline --temperature 0.5" \
  "dec-t05-short --generate-only adapter --adapter v2-baseline --temperature 0.5 --max-new 130" \
  "dec-t09-rep11 --generate-only adapter --adapter v2-baseline --temperature 0.9 --rep-penalty 1.1" \
  "r32-lr2e4 --r 32 --alpha 32 --lr 2e-4 --epochs 2.5 --eval-steps 31" \
  "min25 --min-answer-words 25 --epochs 2.5 --eval-steps 31"; do
  echo "=== $spec"; bash run_exp.sh $spec || echo "(continuing)"
done
