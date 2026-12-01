// Harvest Garden Data Adapter

const dollars = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});

export function formatGardenCents(cents) {
  if (!Number.isSafeInteger(cents)) {
    throw new Error("Invalid monetary value.");
  }

  return dollars.format(cents / 100);
}

export function buildGardenBuckets(buckets, goals) {
  return buckets.map((bucket) => {
    const linkedGoals = goals.filter(
      (goal) => goal.bucket_id === bucket.id
    );

    const goal = linkedGoals[0];

    const allocated = bucket.allocated_amount_cents;

    const progress = goal
      ? Number(goal.progress_percentage)
      : 0;

    if (!Number.isFinite(progress)) {
      throw new Error("Invalid goal progress.");
    }

    return {
      id: String(bucket.id),
      backendId: bucket.id,
      name: bucket.name,
      type: "savings",

      allocatedAmountCents: allocated,

      targetAmountCents:
        goal?.target_amount_cents ?? null,

      remainingAmountCents:
        goal?.remaining_amount_cents ?? null,

      targetDate: goal?.target_date ?? null,

      goals: linkedGoals,

      progress: Math.min(
        100,
        Math.max(0, progress)
      ),

      amountLabel: goal
        ? `${formatGardenCents(allocated)} saved of ${formatGardenCents(goal.target_amount_cents)}`
        : `${formatGardenCents(allocated)} allocated`,
    };
  });
}

export function calculateGardenTotal(buckets) {
  return buckets.reduce((total, bucket) => {
    const next = total + bucket.allocated_amount_cents;

    if (
      !Number.isSafeInteger(bucket.allocated_amount_cents) ||
      !Number.isSafeInteger(next)
    ) {
      throw new Error("Invalid garden total.");
    }

    return next;
  }, 0);
}