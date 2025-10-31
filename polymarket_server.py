#!/usr/bin/env python3
"""
Polymarket Dashboard Server
Fetches data from Polymarket API and serves it via a local web interface
Run: python3 polymarket_server.py
Then open: http://localhost:8000
"""

import json
import http.server
import socketserver
import urllib.request
import urllib.error
from datetime import datetime

PORT = 8000

class PolymarketHandler(http.server.SimpleHTTPRequestHandler):

    def do_GET(self):
        if self.path == '/':
            self.serve_html()
        elif self.path == '/api/markets':
            self.serve_markets()
        else:
            super().do_GET()

    def serve_markets(self):
        """Fetch and serve Polymarket data"""
        try:
            # Fetch data from Polymarket API
            url = 'https://gamma-api.polymarket.com/markets?closed=false&active=true&limit=500'

            with urllib.request.urlopen(url, timeout=10) as response:
                data = response.read()

            # Send response
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(data)

        except urllib.error.URLError as e:
            self.send_error(500, f'Error fetching data: {str(e)}')
        except Exception as e:
            self.send_error(500, f'Server error: {str(e)}')

    def serve_html(self):
        """Serve the dashboard HTML"""
        html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Polymarket Outstanding Bets Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }

        .container {
            max-width: 1800px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }

        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }

        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
        }

        .stat-card .label {
            color: #6c757d;
            font-size: 0.9em;
            margin-bottom: 8px;
        }

        .stat-card .value {
            color: #667eea;
            font-size: 1.8em;
            font-weight: bold;
        }

        .controls {
            padding: 20px 30px;
            background: #f8f9fa;
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }

        .search-box {
            flex: 1;
            min-width: 250px;
        }

        .search-box input {
            width: 100%;
            padding: 12px 20px;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            font-size: 1em;
            transition: border-color 0.3s;
        }

        .search-box input:focus {
            outline: none;
            border-color: #667eea;
        }

        .filter-btn {
            padding: 10px 20px;
            background: white;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            font-size: 0.95em;
            cursor: pointer;
        }

        .refresh-btn {
            padding: 10px 25px;
            background: #28a745;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1em;
            transition: background 0.3s;
        }

        .refresh-btn:hover {
            background: #218838;
        }

        .loading {
            text-align: center;
            padding: 60px;
            font-size: 1.2em;
            color: #6c757d;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .table-container {
            overflow-x: auto;
            padding: 0 30px 30px 30px;
            max-height: 600px;
            overflow-y: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
        }

        thead {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            position: sticky;
            top: 0;
            z-index: 10;
        }

        th {
            padding: 16px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 0.9em;
            letter-spacing: 0.5px;
            cursor: pointer;
            user-select: none;
            white-space: nowrap;
        }

        th:hover {
            background: rgba(255,255,255,0.1);
        }

        td {
            padding: 14px 12px;
            border-bottom: 1px solid #e9ecef;
            font-size: 0.9em;
        }

        tr:hover {
            background: #f8f9fa;
        }

        .question {
            max-width: 500px;
            font-weight: 500;
            line-height: 1.4;
        }

        .category {
            display: inline-block;
            padding: 4px 12px;
            background: #e7f3ff;
            color: #0066cc;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 500;
            white-space: nowrap;
        }

        .probability {
            font-weight: bold;
            color: #667eea;
            white-space: nowrap;
        }

        .volume, .liquidity {
            font-weight: 600;
            color: #28a745;
            white-space: nowrap;
        }

        .outcomes {
            font-size: 0.85em;
            color: #6c757d;
        }

        .error {
            background: #fff3cd;
            border: 2px solid #ffc107;
            color: #856404;
            padding: 20px;
            margin: 30px;
            border-radius: 8px;
        }

        .timestamp {
            text-align: center;
            padding: 20px;
            color: #6c757d;
            font-size: 0.9em;
        }

        .success-badge {
            display: inline-block;
            background: #d4edda;
            color: #155724;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            margin-left: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Polymarket Live Dashboard</h1>
            <p>All Outstanding Bets - Real-time Data <span class="success-badge" id="statusBadge">● Connected</span></p>
        </div>

        <div class="stats" id="stats">
            <div class="stat-card">
                <div class="label">Total Active Markets</div>
                <div class="value" id="totalMarkets">-</div>
            </div>
            <div class="stat-card">
                <div class="label">Total Volume</div>
                <div class="value" id="totalVolume">-</div>
            </div>
            <div class="stat-card">
                <div class="label">Total Liquidity</div>
                <div class="value" id="totalLiquidity">-</div>
            </div>
            <div class="stat-card">
                <div class="label">Categories</div>
                <div class="value" id="totalCategories">-</div>
            </div>
        </div>

        <div class="controls">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="🔍 Search markets by question, category, or keywords...">
            </div>
            <select id="categoryFilter" class="filter-btn">
                <option value="">All Categories</option>
            </select>
            <select id="sortBy" class="filter-btn">
                <option value="volume">Sort by Volume</option>
                <option value="liquidity">Sort by Liquidity</option>
                <option value="question">Sort by Question</option>
            </select>
            <button class="refresh-btn" onclick="loadMarkets()">🔄 Refresh</button>
        </div>

        <div id="content">
            <div class="loading">
                <div class="spinner"></div>
                <p>Loading Polymarket data...</p>
            </div>
        </div>

        <div class="timestamp" id="timestamp"></div>
    </div>

    <script>
        let allMarkets = [];
        let filteredMarkets = [];

        async function loadMarkets() {
            const contentDiv = document.getElementById('content');
            contentDiv.innerHTML = '<div class="loading"><div class="spinner"></div><p>Fetching data from Polymarket API...</p></div>';

            try {
                const response = await fetch('/api/markets');

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }

                allMarkets = await response.json();
                filteredMarkets = [...allMarkets];

                // Update status
                document.getElementById('statusBadge').textContent = '● Connected';
                document.getElementById('statusBadge').style.background = '#d4edda';

                updateStats();
                populateCategoryFilter();
                applyFiltersAndSort();

                document.getElementById('timestamp').textContent =
                    `Last updated: ${new Date().toLocaleString()} | Showing ${filteredMarkets.length} of ${allMarkets.length} markets`;

            } catch (error) {
                document.getElementById('statusBadge').textContent = '● Disconnected';
                document.getElementById('statusBadge').style.background = '#f8d7da';

                contentDiv.innerHTML = `
                    <div class="error">
                        <strong>⚠️ Error loading data:</strong><br>
                        ${error.message}<br><br>
                        <small>Make sure the Python server is running on port ${window.location.port}</small>
                    </div>
                `;
            }
        }

        function updateStats() {
            const totalVolume = allMarkets.reduce((sum, m) => sum + parseFloat(m.volume || 0), 0);
            const totalLiquidity = allMarkets.reduce((sum, m) => sum + parseFloat(m.liquidity || 0), 0);
            const categories = new Set(allMarkets.map(m => m.category).filter(c => c));

            document.getElementById('totalMarkets').textContent = allMarkets.length.toLocaleString();
            document.getElementById('totalVolume').textContent = formatCurrency(totalVolume);
            document.getElementById('totalLiquidity').textContent = formatCurrency(totalLiquidity);
            document.getElementById('totalCategories').textContent = categories.size;
        }

        function populateCategoryFilter() {
            const categories = new Set(allMarkets.map(m => m.category).filter(c => c));
            const sortedCategories = Array.from(categories).sort();

            const select = document.getElementById('categoryFilter');
            const currentValue = select.value;
            select.innerHTML = '<option value="">All Categories</option>';

            sortedCategories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat;
                option.textContent = cat;
                select.appendChild(option);
            });

            select.value = currentValue;
        }

        function applyFiltersAndSort() {
            const searchTerm = document.getElementById('searchInput').value.toLowerCase();
            const categoryFilter = document.getElementById('categoryFilter').value;
            const sortBy = document.getElementById('sortBy').value;

            // Filter
            filteredMarkets = allMarkets.filter(market => {
                const matchesSearch = !searchTerm ||
                    market.question?.toLowerCase().includes(searchTerm) ||
                    market.category?.toLowerCase().includes(searchTerm) ||
                    market.description?.toLowerCase().includes(searchTerm);

                const matchesCategory = !categoryFilter || market.category === categoryFilter;

                return matchesSearch && matchesCategory;
            });

            // Sort
            if (sortBy === 'volume') {
                filteredMarkets.sort((a, b) => parseFloat(b.volume || 0) - parseFloat(a.volume || 0));
            } else if (sortBy === 'liquidity') {
                filteredMarkets.sort((a, b) => parseFloat(b.liquidity || 0) - parseFloat(a.liquidity || 0));
            } else if (sortBy === 'question') {
                filteredMarkets.sort((a, b) => (a.question || '').localeCompare(b.question || ''));
            }

            displayTable(filteredMarkets);

            document.getElementById('timestamp').textContent =
                `Last updated: ${new Date().toLocaleString()} | Showing ${filteredMarkets.length} of ${allMarkets.length} markets`;
        }

        function displayTable(markets) {
            if (markets.length === 0) {
                document.getElementById('content').innerHTML =
                    '<div class="loading"><p>No markets found matching your criteria.</p></div>';
                return;
            }

            let tableHTML = `
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th style="width: 40%">Question</th>
                                <th style="width: 12%">Category</th>
                                <th style="width: 15%">Outcomes</th>
                                <th style="width: 13%">Probabilities (Odds)</th>
                                <th style="width: 10%">Volume</th>
                                <th style="width: 10%">Liquidity</th>
                            </tr>
                        </thead>
                        <tbody>
            `;

            markets.forEach(market => {
                const outcomes = parseJSON(market.outcomes);
                const prices = parseJSON(market.outcomePrices);
                const volume = parseFloat(market.volume || 0);
                const liquidity = parseFloat(market.liquidity || 0);

                const outcomeText = outcomes.slice(0, 3).join(' / ');
                const priceText = prices.slice(0, 3).map(p => `${(parseFloat(p) * 100).toFixed(1)}%`).join(' / ');

                tableHTML += `
                    <tr>
                        <td class="question">${escapeHtml(market.question || 'N/A')}</td>
                        <td><span class="category">${escapeHtml(market.category || 'Other')}</span></td>
                        <td class="outcomes">${escapeHtml(outcomeText)}</td>
                        <td class="probability">${priceText || 'N/A'}</td>
                        <td class="volume">${formatCurrency(volume)}</td>
                        <td class="liquidity">${formatCurrency(liquidity)}</td>
                    </tr>
                `;
            });

            tableHTML += `
                        </tbody>
                    </table>
                </div>
            `;

            document.getElementById('content').innerHTML = tableHTML;
        }

        function parseJSON(str) {
            try {
                return typeof str === 'string' ? JSON.parse(str) : (Array.isArray(str) ? str : []);
            } catch {
                return [];
            }
        }

        function formatCurrency(amount) {
            if (amount >= 1000000) {
                return `$${(amount / 1000000).toFixed(2)}M`;
            } else if (amount >= 1000) {
                return `$${(amount / 1000).toFixed(1)}K`;
            } else {
                return `$${amount.toFixed(0)}`;
            }
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        // Event listeners
        document.getElementById('searchInput').addEventListener('input', applyFiltersAndSort);
        document.getElementById('categoryFilter').addEventListener('change', applyFiltersAndSort);
        document.getElementById('sortBy').addEventListener('change', applyFiltersAndSort);

        // Auto-refresh every 2 minutes
        setInterval(loadMarkets, 120000);

        // Load data on page load
        loadMarkets();
    </script>
</body>
</html>"""

        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), PolymarketHandler) as httpd:
        print(f"")
        print(f"=" * 60)
        print(f"🚀 Polymarket Dashboard Server Running!")
        print(f"=" * 60)
        print(f"")
        print(f"📊 Open your browser and go to:")
        print(f"")
        print(f"    http://localhost:{PORT}")
        print(f"")
        print(f"=" * 60)
        print(f"Press Ctrl+C to stop the server")
        print(f"")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print(f"\n\n✅ Server stopped")
