# Agent Configuration

# All 150+ checks organized by category
CHECK_DEFINITIONS = {
    "Company Fundamentals": [
        {
            "name": "Legal entity structure verification",
            "description": "Verify legal entity structure and jurisdiction",
            "query": "What is the company's legal entity structure? What jurisdiction is it registered in? Is this structure appropriate for the business model?"
        },
        {
            "name": "Company registration validation",
            "description": "Validate company registration date and historical timeline",
            "query": "When was the company officially registered? What is the historical timeline of major milestones?"
        },
        {
            "name": "Cap table analysis",
            "description": "Analyze cap table structure and founder equity distribution",
            "query": "What does the cap table look like? How is equity distributed among founders? Are there any concerning ownership structures?"
        },
        {
            "name": "Funding history verification",
            "description": "Verify previous funding rounds (amounts, dates, investors)",
            "query": "What funding rounds has the company raised? Who are the investors? What were the valuations?"
        },
        {
            "name": "Employee count validation",
            "description": "Validate employee count across sources",
            "query": "How many employees does the company have? Is this consistent across different sources?"
        },
        {
            "name": "Office locations verification",
            "description": "Verify office locations and physical presence",
            "query": "Where are the company's offices located? Is there physical presence or is it fully remote?"
        },
        {
            "name": "Business model clarity",
            "description": "Assess business model clarity and revenue stream identification",
            "query": "What is the business model? How does the company make money? Are revenue streams clearly defined?"
        },
        {
            "name": "Mission statement alignment",
            "description": "Evaluate mission statement alignment with actual operations",
            "query": "What is the company's mission? Does it align with actual operations and product offerings?"
        },
        {
            "name": "IP/trademark status",
            "description": "Verify company name trademark and IP registration status",
            "query": "Does the company have trademark protection? What patents or IP does it own?"
        },
        {
            "name": "Corporate governance",
            "description": "Assess corporate governance structure (board composition)",
            "query": "What is the board composition? What corporate governance structures are in place?"
        },
        {
            "name": "Founder background verification",
            "description": "Verify founder backgrounds (LinkedIn, previous ventures)",
            "query": "Who are the founders? What are their backgrounds and previous experience? Any successful exits?"
        },
        {
            "name": "Key personnel retention",
            "description": "Analyze key personnel retention rates",
            "query": "What are the retention rates for key personnel? Any recent departures of important team members?"
        },
        {
            "name": "Pivot history",
            "description": "Identify company pivots or significant strategy changes",
            "query": "Has the company pivoted? What were the reasons and outcomes of any strategy changes?"
        },
        {
            "name": "Subsidiary relationships",
            "description": "Analyze subsidiary and parent company relationships",
            "query": "Does the company have subsidiaries or parent companies? What are these relationships?"
        },
        {
            "name": "Valuation trend analysis",
            "description": "Analyze current valuation vs. historical valuations trend",
            "query": "What is the current valuation? How has valuation trended over time? Any down rounds?"
        }
    ],
    "Market Analysis": [
        {
            "name": "TAM calculation validation",
            "description": "Validate Total Addressable Market calculation methodology",
            "query": "What is the TAM? How was it calculated? Is the methodology sound?"
        },
        {
            "name": "SAM realistic assessment",
            "description": "Assess Serviceable Addressable Market realistically",
            "query": "What is the SAM? Is this a realistic estimate based on the company's capabilities?"
        },
        # ... (Continue with remaining 23 market analysis checks)
    ],
    # ... (Continue with remaining 9 categories)
}

# Agent execution settings
AGENT_SETTINGS = {
    "parallel_execution": True,
    "max_concurrent_agents": 5,
    "timeout_seconds": 300,
    "retry_attempts": 2,
    "min_confidence_threshold": 0.6
}

# Scoring weights (can be overridden by database check_weights)
DEFAULT_CATEGORY_WEIGHTS = {
    "Company Fundamentals": 1.2,
    "Market Analysis": 1.5,
    "Competitive Landscape": 1.3,
    "Product Validation": 1.2,
    "Traction & Metrics": 1.5,
    "Financial Health": 1.5,
    "Team & Execution": 1.3,
    "Risks & Red Flags": 1.4,
    "Go-to-Market": 1.1,
    "Strategic & Industry-Specific": 1.2,
    "Exit & Return Potential": 1.3
}
