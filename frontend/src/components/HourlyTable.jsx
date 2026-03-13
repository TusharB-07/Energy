
import React from 'react';

const RiskBadge = ({ risk }) => {
    const riskStyles = {
        LOW: 'bg-success/20 text-success',
        MEDIUM: 'bg-warning/20 text-warning',
        HIGH: 'bg-danger/20 text-danger',
    };
    return (
        <span className={`px-2.5 py-0.5 text-xs font-semibold rounded-full ${riskStyles[risk]}`}>
            {risk}
        </span>
    );
};

const HourlyTable = ({ data }) => {
    return (
        <div className="max-h-[400px] overflow-y-auto pr-2">
            <table className="w-full text-left table-auto">
                <thead className="sticky top-0 bg-gray-800/80 backdrop-blur-sm">
                    <tr>
                        <th className="p-3 text-sm font-semibold text-gray-400">Hour</th>
                        <th className="p-3 text-sm font-semibold text-gray-400 text-right">Load (MW)</th>
                        <th className="p-3 text-sm font-semibold text-gray-400 text-center">Risk</th>
                        <th className="p-3 text-sm font-semibold text-gray-400 text-center">Peak</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-gray-700/50">
                    {data.map((item, index) => (
                        <tr key={index} className="hover:bg-gray-700/40 transition-colors">
                            <td className="p-3 text-primary font-semibold">
                                {new Date(item.hour).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                            </td>
                            <td className="p-3 text-white font-mono text-right">
                                {item.load.toFixed(0)}
                            </td>
                            <td className="p-3 text-center">
                                <RiskBadge risk={item.overload_risk} />
                            </td>
                            <td className="p-3 text-center text-yellow-300">
                                {item.is_peak ? '★' : ''}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default HourlyTable;
