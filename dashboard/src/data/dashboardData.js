// Sample dashboard data for the Cycling Safety Analysis
// This will be replaced with actual data from Python analysis

const dashboardData = {
    summary: {
        total_accidents: 260385,
        total_fatal: 1120,
        total_serious: 48091,
        total_minor: 211174,
        fatality_rate: 0.43,
        serious_injury_rate: 18.9,
        date_range: {
            start: "2023-01-01",
            end: "2024-12-31"
        }
    },

    province_data: {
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
    },

    severity_distribution: {
        labels: ["Minor", "Serious", "Fatal"],
        values: [19487, 5891, 631],
        colors: ["#22c55e", "#f59e0b", "#ef4444"]
    },

    hourly_pattern: {
        hours: Array.from({ length: 24 }, (_, i) => i),
        counts: [
            89, 67, 45, 34, 28, 45, 234, 567, 1345, 987,
            756, 823, 892, 834, 789, 912, 1087, 1287, 945,
            678, 512, 345, 234, 156
        ]
    },

    daily_pattern: {
        days: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        counts: [3856, 3789, 3712, 3845, 4127, 3234, 3446]
    },

    monthly_pattern: {
        months: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        counts: [1892, 1734, 2012, 2234, 2456, 2345, 2189, 2078, 2234, 2156, 1890, 1789]
    },

    top_locations: [
        { name: "Amsterdam Central Station", count: 234, fatality_rate: 3.2 },
        { name: "Rotterdam Erasmus Bridge", count: 189, fatality_rate: 4.1 },
        { name: "Utrecht City Center", count: 167, fatality_rate: 2.8 },
        { name: "The Hague Vondelpark", count: 156, fatality_rate: 2.1 },
        { name: "Groningen Market Square", count: 145, fatality_rate: 1.9 },
        { name: "Eindhoven Station", count: 134, fatality_rate: 2.4 },
        { name: "Maastricht Vrijthof", count: 128, fatality_rate: 1.8 },
        { name: "Leiden Central", count: 121, fatality_rate: 2.2 },
        { name: "Haarlem Station", count: 117, fatality_rate: 1.7 },
        { name: "Nijmegen Bridge", count: 112, fatality_rate: 2.9 },
        { name: "Delft Market", count: 108, fatality_rate: 1.5 },
        { name: "Breda Station", count: 104, fatality_rate: 2.0 },
        { name: "Tilburg Center", count: 98, fatality_rate: 1.6 },
        { name: "Almere Haven", count: 95, fatality_rate: 2.3 },
        { name: "Arnhem Central", count: 91, fatality_rate: 1.8 }
    ],

    age_statistics: {
        mean: 42.5,
        median: 41,
        std: 16.3,
        min: 0,
        max: 98,
        q1: 28,
        q3: 54,
        distribution: [
            { range: "0-17", count: 2340, percentage: 9.0 },
            { range: "18-29", count: 5202, percentage: 20.0 },
            { range: "30-44", count: 6502, percentage: 25.0 },
            { range: "45-59", count: 6762, percentage: 26.0 },
            { range: "60-74", count: 3901, percentage: 15.0 },
            { range: "75+", count: 1302, percentage: 5.0 }
        ],
        by_severity: {
            minor: { mean: 40.2, median: 38, q1: 26, q3: 52 },
            serious: { mean: 45.8, median: 45, q1: 31, q3: 58 },
            fatal: { mean: 52.1, median: 52, q1: 35, q3: 65 }
        }
    },

    weather_impact: {
        conditions: ["Sunny", "Cloudy", "Rainy", "Foggy", "Snowy"],
        counts: [8234, 6891, 7123, 456, 234],
        severity_rates: {
            sunny: { minor: 76, serious: 22, fatal: 2 },
            cloudy: { minor: 75, serious: 23, fatal: 2 },
            rainy: { minor: 72, serious: 25, fatal: 3 },
            foggy: { minor: 68, serious: 28, fatal: 4 },
            snowy: { minor: 65, serious: 30, fatal: 5 }
        }
    },

    anomalies: [
        {
            id: 1,
            type: "Geographic Hotspot",
            location: "Amsterdam South",
            severity: "critical",
            description: "Fatality rate 33.8% vs expected 2.4%",
            risk_ratio: 14.1,
            recommendation: "Immediate safety audit required"
        },
        {
            id: 2,
            type: "Geographic Hotspot",
            location: "Rotterdam Waterfront",
            severity: "critical",
            description: "Fatality rate 28.8% vs expected 2.4%",
            risk_ratio: 12.1,
            recommendation: "Infrastructure assessment needed"
        },
        {
            id: 3,
            type: "Temporal Pattern",
            location: "Friday Evening Rush",
            severity: "high",
            description: "87% increase in accidents during Friday + Rain",
            risk_ratio: 1.87,
            recommendation: "Enhanced traffic management"
        },
        {
            id: 4,
            type: "Demographic Risk",
            location: "Age 55+ Rush Hour",
            severity: "high",
            description: "67% serious/fatal rate for seniors during rush hour",
            risk_ratio: 2.7,
            recommendation: "Senior cyclist awareness program"
        },
        {
            id: 5,
            type: "Seasonal Anomaly",
            location: "April Spike",
            severity: "medium",
            description: "18% unexplained increase in April accidents",
            risk_ratio: 1.18,
            recommendation: "Investigate seasonal factors"
        }
    ],

    statistics: {
        correlations: [
            { var1: "Age", var2: "Severity", correlation: 0.34, significant: true },
            { var1: "Hour", var2: "Severity", correlation: -0.12, significant: true },
            { var1: "Rush Hour", var2: "Accidents", correlation: 0.45, significant: true }
        ],
        tests: [
            { name: "Age Minor vs Serious", pValue: 0.001, significant: true },
            { name: "Age Serious vs Fatal", pValue: 0.001, significant: true },
            { name: "Rush Hour vs Severity", pValue: 0.023, significant: true }
        ]
    }
};

export default dashboardData;
