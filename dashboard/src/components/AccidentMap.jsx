import React from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, Tooltip } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

// Netherlands province coordinates (center points)
const PROVINCE_COORDS = {
    'Zuid-Holland': { lat: 51.9851, lng: 4.4929, name: 'Zuid-Holland' },
    'Noord-Holland': { lat: 52.5206, lng: 4.7886, name: 'Noord-Holland' },
    'Noord-Brabant': { lat: 51.4826, lng: 5.2324, name: 'Noord-Brabant' },
    'Gelderland': { lat: 52.0454, lng: 5.8719, name: 'Gelderland' },
    'Utrecht': { lat: 52.0907, lng: 5.1214, name: 'Utrecht' },
    'Overijssel': { lat: 52.4388, lng: 6.5016, name: 'Overijssel' },
    'Limburg': { lat: 51.2425, lng: 5.9850, name: 'Limburg' },
    'Friesland': { lat: 53.1642, lng: 5.7817, name: 'Friesland' },
    'Groningen': { lat: 53.2194, lng: 6.5665, name: 'Groningen' },
    'Drenthe': { lat: 52.9476, lng: 6.6231, name: 'Drenthe' },
    'Flevoland': { lat: 52.5279, lng: 5.5950, name: 'Flevoland' },
    'Zeeland': { lat: 51.4940, lng: 3.8497, name: 'Zeeland' }
};

// Color scale based on accident count
const getColor = (count, max) => {
    const ratio = count / max;
    if (ratio > 0.7) return '#e74c3c'; // Red - high
    if (ratio > 0.4) return '#f39c12'; // Orange - medium
    if (ratio > 0.2) return '#f1c40f'; // Yellow - moderate
    return '#2ecc71'; // Green - low
};

// Circle size based on count
const getRadius = (count, max) => {
    const minRadius = 15;
    const maxRadius = 45;
    return minRadius + (count / max) * (maxRadius - minRadius);
};

const AccidentMap = ({ data }) => {
    // Default data if not provided
    const provinceData = data || {
        'Zuid-Holland': 64949,
        'Noord-Holland': 41283,
        'Noord-Brabant': 39632,
        'Gelderland': 30990,
        'Utrecht': 19525,
        'Overijssel': 16018,
        'Limburg': 15990,
        'Friesland': 7392,
        'Groningen': 7329,
        'Drenthe': 6174,
        'Flevoland': 5780,
        'Zeeland': 5323
    };

    const maxCount = Math.max(...Object.values(provinceData));
    const totalAccidents = Object.values(provinceData).reduce((a, b) => a + b, 0);

    // Netherlands center
    const center = [52.1326, 5.2913];

    return (
        <div className="chart-container">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
                🗺️ Accident Distribution by Province
            </h3>
            <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
                Total: {totalAccidents.toLocaleString()} accidents • Circle size = accident count
            </p>

            <div style={{ height: '450px', borderRadius: '12px', overflow: 'hidden' }}>
                <MapContainer
                    center={center}
                    zoom={7}
                    style={{ height: '100%', width: '100%' }}
                    scrollWheelZoom={true}
                >
                    <TileLayer
                        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    />

                    {Object.entries(provinceData).map(([province, count]) => {
                        const coords = PROVINCE_COORDS[province];
                        if (!coords) return null;

                        return (
                            <CircleMarker
                                key={province}
                                center={[coords.lat, coords.lng]}
                                radius={getRadius(count, maxCount)}
                                pathOptions={{
                                    fillColor: getColor(count, maxCount),
                                    fillOpacity: 0.7,
                                    color: '#fff',
                                    weight: 2
                                }}
                            >
                                <Tooltip permanent direction="center" className="province-tooltip">
                                    <span style={{ fontWeight: 'bold', fontSize: '10px' }}>
                                        {count > 10000 ? `${(count / 1000).toFixed(0)}K` : count.toLocaleString()}
                                    </span>
                                </Tooltip>
                                <Popup>
                                    <div style={{ textAlign: 'center' }}>
                                        <h4 style={{ margin: '0 0 8px 0', fontWeight: 'bold' }}>{province}</h4>
                                        <p style={{ margin: 0, fontSize: '18px', fontWeight: 'bold', color: getColor(count, maxCount) }}>
                                            {count.toLocaleString()}
                                        </p>
                                        <p style={{ margin: '4px 0 0 0', fontSize: '12px', color: '#666' }}>
                                            accidents ({((count / totalAccidents) * 100).toFixed(1)}%)
                                        </p>
                                    </div>
                                </Popup>
                            </CircleMarker>
                        );
                    })}
                </MapContainer>
            </div>

            {/* Legend */}
            <div className="flex justify-center gap-4 mt-4 text-sm">
                <div className="flex items-center gap-1">
                    <span className="w-3 h-3 rounded-full" style={{ backgroundColor: '#e74c3c' }}></span>
                    <span className="text-gray-600 dark:text-gray-400">High</span>
                </div>
                <div className="flex items-center gap-1">
                    <span className="w-3 h-3 rounded-full" style={{ backgroundColor: '#f39c12' }}></span>
                    <span className="text-gray-600 dark:text-gray-400">Medium</span>
                </div>
                <div className="flex items-center gap-1">
                    <span className="w-3 h-3 rounded-full" style={{ backgroundColor: '#f1c40f' }}></span>
                    <span className="text-gray-600 dark:text-gray-400">Moderate</span>
                </div>
                <div className="flex items-center gap-1">
                    <span className="w-3 h-3 rounded-full" style={{ backgroundColor: '#2ecc71' }}></span>
                    <span className="text-gray-600 dark:text-gray-400">Low</span>
                </div>
            </div>
        </div>
    );
};

export default AccidentMap;
