
import React, { useState, useEffect } from 'react';

const ProgressBar = ({ label, value, color, tick }) => {
    const displayValue = (value + tick).toFixed(1);
    return (
        <div>
            <div className="flex justify-between items-center mb-1">
                <span className="text-sm font-semibold" style={{ color }}>{label}</span>
                <span className="text-sm font-mono text-white">{displayValue}%</span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2.5">
                <div 
                    className="h-2.5 rounded-full transition-all duration-500 ease-out" 
                    style={{ width: `${displayValue}%`, backgroundColor: color }}
                ></div>
            </div>
        </div>
    );
};

const ModelAccuracy = ({ accuracy }) => {
    const [arimaTick, setArimaTick] = useState(0);
    const [lstmTick, setLstmTick] = useState(0);

    useEffect(() => {
        const interval = setInterval(() => {
            setArimaTick((Math.random() - 0.5) * 0.2);
            setLstmTick((Math.random() - 0.5) * 0.2);
        }, 1500);

        return () => clearInterval(interval);
    }, []);

    return (
        <div className="space-y-4">
            <ProgressBar 
                label="ARIMA Accuracy" 
                value={accuracy.arima_accuracy} 
                color="#4ecdc4"
                tick={arimaTick}
            />
            <ProgressBar 
                label="LSTM Accuracy" 
                value={accuracy.lstm_accuracy} 
                color="#a78bfa"
                tick={lstmTick}
            />
             <div className="text-center pt-2">
                <p className="text-lg font-bold text-primary">{accuracy.hybrid_accuracy.toFixed(1)}%</p>
                <p className="text-xs text-gray-400">Hybrid Model Accuracy</p>
            </div>
        </div>
    );
};

export default ModelAccuracy;
