for spec in \
  "base-rag --generate-only base --rag 3" \
  "v2-rag-infer --generate-only adapter --adapter v2-baseline --rag 3" \
  "rag-train --rag 3 --epochs 2.5 --eval-steps 31"; do
  echo "=== $spec"; bash run_exp.sh $spec || echo "(continuing)"
done
