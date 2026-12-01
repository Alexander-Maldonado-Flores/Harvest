// Harvest Garden State Provider

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";

import { getBuckets } from "../services/bucketService";
import { getGoals } from "../services/goalService";

const BucketPreviewContext = createContext(null);

export function BucketPreviewProvider({ children }) {
  const [buckets, setBuckets] = useState([]);
  const [goals, setGoals] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const requestId = useRef(0);

  const refresh = useCallback(async () => {
    const currentRequest = ++requestId.current;

    setLoading(true);
    setError(null);

    try {
      const [bucketData, goalData] = await Promise.all([
        getBuckets(),
        getGoals(),
      ]);

      if (
        !Array.isArray(bucketData) ||
        !Array.isArray(goalData)
      ) {
        throw new Error("Invalid garden response.");
      }

      if (currentRequest !== requestId.current) {
        return false;
      }

      setBuckets(bucketData);
      setGoals(goalData);

      return true;
    } catch (err) {
      if (currentRequest === requestId.current) {
        setError(
          err.message || "Unable to load your garden."
        );
      }

      return false;
    } finally {
      if (currentRequest === requestId.current) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    refresh();

    return () => {
      requestId.current++;
    };
  }, [refresh]);

  return (
    <BucketPreviewContext.Provider
      value={{
        buckets,
        goals,
        loading,
        error,
        refresh,
      }}
    >
      {children}
    </BucketPreviewContext.Provider>
  );
}

export function useBucketPreview() {
  const context = useContext(BucketPreviewContext);

  if (!context) {
    throw new Error(
      "Garden state provider is unavailable."
    );
  }

  return context;
}