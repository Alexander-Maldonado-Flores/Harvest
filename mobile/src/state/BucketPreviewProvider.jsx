import { createContext, useContext, useRef, useState } from "react";
import { gardenPreview } from "../constants/gardenPreview";

const BucketPreviewContext = createContext(null);
const dollars = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

function describeDraft(bucket) {
  const money = dollars.format(Number(bucket.previewAmount));
  return {
    ...bucket,
    amountLabel: bucket.type === "payoff"
      ? money + " remaining of " + money
      : "$0.00 saved of " + money,
    progress: 0,
  };
}

export function BucketPreviewProvider({ children }) {
  const [buckets, setBuckets] = useState(gardenPreview.buckets);
  const nextId = useRef(0);

  function create(values) {
    const bucket = describeDraft({ ...values, id: "preview-" + nextId.current++ });
    setBuckets((previous) => [bucket, ...previous]);
  }

  function edit(id, values) {
    setBuckets((previous) => previous.map((bucket) => {
      if (bucket.id !== id) return bucket;
      return bucket.previewAmount === undefined
        ? { ...bucket, name: values.name, previewApy: values.previewApy }
        : describeDraft({ ...bucket, ...values });
    }));
  }

  function remove(id) {
    setBuckets((previous) => previous.filter((bucket) => bucket.id !== id));
  }

  return (
    <BucketPreviewContext.Provider value={{ buckets, create, edit, remove }}>
      {children}
    </BucketPreviewContext.Provider>
  );
}

export function useBucketPreview() {
  return useContext(BucketPreviewContext);
}
