// Harvest Garden Data Adapter
//JS currency formatter for us dolalrs
const dollars = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});
// this formats cents into dollars while also validating the input

export function formatGardenCents(cents) {
  if (!Number.isSafeInteger(cents)) {
    throw new Error("Invalid monetary value.");
  }

  return dollars.format(cents / 100);
}

//this part connects goals to bucekts
export function buildGardenBuckets(buckets, goals) {
  return buckets.map((bucket) => {
    const linkedGoals = goals.filter(
      (goal) => goal.bucket_id === bucket.id
    );

    const goal = linkedGoals[0]; //selects first goal linked to the bucket so it can be displayed

    const allocated = bucket.allocated_amount_cents; //amount of money allocated to the bucket

    const progress = goal
      ? Number(goal.progress_percentage) //if a goal exists then get the progress percentage
      : 0;

    if (!Number.isFinite(progress)) {
      throw new Error("Invalid goal progress."); //input validation
    }
 //this return basically organizes the data for the front end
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

      progress: Math.min( //keeps progress between 0 and 100
        100,
        Math.max(0, progress)
      ),
//this just displays the amount saved and the target amount
      amountLabel: goal
        ? `${formatGardenCents(allocated)} saved of ${formatGardenCents(goal.target_amount_cents)}`
        : `${formatGardenCents(allocated)} allocated`,
    };
  });
}
//this is where the calculation of the total allocted amount in the garden is done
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