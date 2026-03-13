
import { useState, useEffect, useCallback } from 'react';
import forecastApi from '../api/forecastApi';

const useForecast = (requestBody) => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const fetchData = useCallback(async () => {
        setLoading(true);
        setError(null);
        try {
            const response = await forecastApi.post('/api/forecast', requestBody);
            setData(response.data);
        } catch (err) {
            setError(err);
            console.error("Failed to fetch forecast:", err);
        } finally {
            setLoading(false);
        }
    }, [JSON.stringify(requestBody)]); // Use stringify to compare object content

    // Initial fetch and refetch on body change
    useEffect(() => {
        fetchData();
    }, [fetchData]);

    // Auto-refetch every 5 minutes
    useEffect(() => {
        const intervalId = setInterval(() => {
            console.log("Auto-refreshing forecast data...");
            fetchData();
        }, 5 * 60 * 1000); // 5 minutes

        return () => clearInterval(intervalId);
    }, [fetchData]);

    const retry = () => {
        fetchData();
    };

    return { data, loading, error, retry };
};

export default useForecast;
