document.addEventListener('DOMContentLoaded', function() {
    const timePicker = document.getElementById('time-picker');
    const queryForm = document.getElementById('query-form');
    const resultsContainer = document.getElementById('results-container');

    timePicker.addEventListener('change', function() {
        const selectedTime = timePicker.value;
        fetchPerformanceData(selectedTime);
    });

    queryForm.addEventListener('submit', function(event) {
        event.preventDefault();
        const queryInput = document.getElementById('query-input').value;
        const selectedTime = timePicker.value;
        queryClaudeAPI(queryInput, selectedTime);
    });

    function fetchPerformanceData(timeframe) {
        fetch(`/api/performance-data?timeframe=${timeframe}`)
            .then(response => response.json())
            .then(data => {
                displayPerformanceData(data);
            })
            .catch(error => console.error('Error fetching performance data:', error));
    }

    function displayPerformanceData(data) {
        resultsContainer.innerHTML = '';
        data.forEach(item => {
            const div = document.createElement('div');
            div.textContent = `Metric: ${item.metric}, Value: ${item.value}`;
            resultsContainer.appendChild(div);
        });
    }

    function queryClaudeAPI(query, timeframe) {
        fetch('/api/query-claude', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: query, timeframe: timeframe })
        })
        .then(response => response.json())
        .then(data => {
            displayClaudeResponse(data);
        })
        .catch(error => console.error('Error querying Claude API:', error));
    }

    function displayClaudeResponse(data) {
        const responseDiv = document.createElement('div');
        responseDiv.textContent = `Claude Response: ${data.response}`;
        resultsContainer.appendChild(responseDiv);
    }
});