# Polymarket Dashboard Server

A lightweight Python server that fetches and displays live Polymarket betting markets through an interactive web dashboard.

## Features

- **Real-time Data**: Fetches up to 500 active markets from Polymarket API
- **Interactive Dashboard**: Beautiful, responsive web interface with:
  - Live statistics (total markets, volume, liquidity, categories)
  - Search functionality across questions, categories, and keywords
  - Category filtering
  - Multiple sorting options (volume, liquidity, question)
  - Auto-refresh every 2 minutes
- **Zero Dependencies**: Uses only Python standard library
- **Single File**: Everything embedded in one Python script

## Requirements

- Python 3.6+
- No external dependencies required!

## Installation

1. Clone this repository:
```bash
git clone https://github.com/MisterPetrosN/Polynews.git
cd Polynews
```

2. Make the script executable (optional):
```bash
chmod +x polymarket_server.py
```

## Usage

1. Start the server:
```bash
python3 polymarket_server.py
```

2. Open your browser and navigate to:
```
http://localhost:8000
```

3. The dashboard will automatically load and display all active Polymarket betting markets.

## Features Breakdown

### Dashboard Components

- **Statistics Panel**: Shows aggregated metrics across all markets
  - Total active markets count
  - Total trading volume
  - Total liquidity
  - Number of unique categories

- **Search & Filters**:
  - Real-time search across market questions and descriptions
  - Category dropdown filter
  - Sort by volume, liquidity, or alphabetically

- **Markets Table**: Displays detailed information for each market:
  - Question/Title
  - Category
  - Possible outcomes
  - Current probabilities (as percentages)
  - Trading volume
  - Available liquidity

### Auto-Refresh

The dashboard automatically refreshes data from the API every 2 minutes to keep information current.

## API Endpoint

The server exposes a local API endpoint:

- `GET /api/markets` - Returns JSON data of all active markets from Polymarket

## Technical Details

- **Server**: Python's built-in `http.server` module
- **Port**: 8000 (configurable by changing the `PORT` variable)
- **API Source**: Polymarket Gamma API (`https://gamma-api.polymarket.com/markets`)
- **Data Limit**: 500 markets per request

## Troubleshooting

**Server won't start:**
- Check if port 8000 is already in use
- Try changing the `PORT` variable in the script

**Data not loading:**
- Check your internet connection
- Verify the Polymarket API is accessible
- Check browser console for errors

**Timeout errors:**
- The API has a 10-second timeout
- This is normal if the API is slow or unavailable

## License

MIT License - Feel free to use and modify as needed.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Disclaimer

This tool is for informational purposes only. It fetches publicly available data from Polymarket's API. Always verify information and use responsibly.
