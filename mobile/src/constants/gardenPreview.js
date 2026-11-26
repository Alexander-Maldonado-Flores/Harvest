// Fixed synthetic UI fixtures. Financial values will come from the backend.
export const gardenPreview = {
  harvestBalance: "$2,480",
  trackedFunds: "$2,900",
  outstandingDebt: "$420",
  savedTowardGoals: "$1,530",
  remainingPayoff: "$420",
  buckets: [
    {
      id: "emergency",
      name: "Emergency fund",
      type: "savings",
      amountLabel: "$1,200 saved of $2,000",
      progress: 60,
    },
    {
      id: "travel",
      name: "Travel fund",
      type: "savings",
      amountLabel: "$330 saved of $1,000",
      progress: 33,
    },
    {
      id: "laptop",
      name: "Laptop payoff",
      type: "payoff",
      amountLabel: "$420 remaining of $1,200",
      progress: 65,
    },
  ],
};
