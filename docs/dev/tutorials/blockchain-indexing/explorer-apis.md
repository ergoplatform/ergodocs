---
tags:
  - Indexing
  - Explorer API
  - Public API
  - Off-Chain
  - REST API
  - Examples
  - Rate Limiting
---

# Indexing Strategy: Using Public Explorer APIs

One of the simplest ways to access indexed Ergo blockchain data for your dApp or service is by utilizing the public APIs provided by blockchain explorers. This approach avoids the need to run your own node or indexer but comes with trade-offs regarding control, performance, and flexibility.

## Concept

Public explorers like [explorer.ergoplatform.com](https://explorer.ergoplatform.com/en/), [ergexplorer.com](https://ergexplorer.com/), and [ergoscan.me](https://ergoscan.me/) maintain their own indexed databases of the Ergo blockchain. They expose this data through public APIs, often RESTful, allowing developers to query for information programmatically.

## How It Works

1. **Identify Explorer & API Docs:** Choose an explorer whose API provides the endpoints you need. Review their API documentation carefully to understand available queries, request/response formats, authentication (if any), and usage limitations (especially rate limits).
    * Ergo Explorer API Docs: [api.ergoplatform.com/api/v1/docs/](https://api.ergoplatform.com/api/v1/docs/)
    * ErgoScan API Docs: [api.ergoscan.me/docs](https://api.ergoscan.me/docs) (Explorer API `/api/v1` and `/api/v0` paths; rate limits listed)
2. **Make API Requests:** Your application makes standard HTTP requests (GET, POST, etc.) to the explorer's API endpoints using libraries like `axios` (JS/TS), `requests` (Python), or built-in fetch functions.
3. **Process Response:** Your application parses the JSON (or other format) response from the API and uses the data. Implement robust error handling for network issues, API errors (like 404 Not Found or 429 Too Many Requests), and unexpected response formats.

## Common API Endpoints

Below are examples of common endpoints available from the main Ergo Explorer API (`api.ergoplatform.com`). Other explorers often provide similar functionality, but check their specific documentation. The ErgoScan API (`api.ergoscan.me`) also supports the Explorer paths below. Check pagination, error handling and rate limits for the provider you choose.

### Ergo Explorer API (`api.ergoplatform.com`)

| Endpoint                                      | Description                      | Example URL                                                                                                |
| :-------------------------------------------- | :------------------------------- | :--------------------------------------------------------------------------------------------------------- |
| `/api/v1/addresses/{address}/transactions`    | Get address transactions         | `https://api.ergoplatform.com/api/v1/addresses/9fp7UamXjd9hT9emTNAPPWSi7egUkbE69yFSxvGx5aE5qr1y1Wn/transactions` |
| `/api/v1/addresses/{address}/balance/confirmed` | Get confirmed balance            | `https://api.ergoplatform.com/api/v1/addresses/9fp7UamXjd9hT9emTNAPPWSi7egUkbE69yFSxvGx5aE5qr1y1Wn/balance/confirmed` |
| `/api/v1/boxes/unspent/byAddress/{address}`   | Get unspent boxes by address     | `https://api.ergoplatform.com/api/v1/boxes/unspent/byAddress/9fp7UamXjd9hT9emTNAPPWSi7egUkbE69yFSxvGx5aE5qr1y1Wn` |
| `/api/v1/boxes/unspent/byErgoTree/{ergoTree}` | Get unspent boxes by ErgoTree    | `https://api.ergoplatform.com/api/v1/boxes/unspent/byErgoTree/{ergoTreeHex}`                               |
| `/api/v1/boxes/unspent/byTokenId/{tokenId}`   | Get unspent boxes containing token | `https://api.ergoplatform.com/api/v1/boxes/unspent/byTokenId/03faf2cb329f2e90d6d23b58d91bbb6c046aa143261cc21f52fbe2824bfcbf04?limit=1` |
| `/api/v1/boxes/{boxId}`                       | Get box by ID                    | `https://api.ergoplatform.com/api/v1/boxes/a49076f75e8446fec018d5d32cddf6e05575ef1273232e680f4cd5d716f4e78b` |
| `/api/v1/transactions/{txId}`                 | Get transaction by ID            | `https://api.ergoplatform.com/api/v1/transactions/695f7249f70e4d7ec6239694e1cc720f3e37c217bd54fbad74e7fdfbaf9415f9` |
| `/api/v1/tokens/{tokenId}`                    | Get token information            | `https://api.ergoplatform.com/api/v1/tokens/03faf2cb329f2e90d6d23b58d91bbb6c046aa143261cc21f52fbe2824bfcbf04` |
| `/api/v1/blocks/{blockId}`                    | Get block by ID                  | `https://api.ergoplatform.com/api/v1/blocks/b5d445e439a552ecb8ad61d41b8308607ae1e1c7c0d2551a57ea0da0ad9a630c` |
| `/api/v1/info`                                | Get blockchain info              | `https://api.ergoplatform.com/api/v1/info`                                                                 |

*(Note: Replace placeholders like `{address}`, `{ergoTreeHex}`, `{tokenId}`, `{boxId}`, `{txId}`, `{blockId}` with actual values.)*

## Code Examples

### Follow a token from its ID to its issuance block

A token ID, box ID, transaction ID and block ID are all 32-byte values, but the API does not use them interchangeably. Start with the SigUSD token in the table and follow fields from one response to the next. This Python 3 example uses only the standard library and reads public mainnet data. It does not need a wallet.

```python
import json
from urllib.request import urlopen

api = "https://api.ergoplatform.com/api/v1"
token_id = "03faf2cb329f2e90d6d23b58d91bbb6c046aa143261cc21f52fbe2824bfcbf04"

def read(path):
    with urlopen(api + path, timeout=15) as response:
        return json.load(response)

token = read("/tokens/" + token_id)
box = read("/boxes/" + token["boxId"])
tx = read("/transactions/" + box["transactionId"])
print(tx["id"], tx["blockId"], tx["inclusionHeight"])
```

For this token, the transaction ID starts with `695f7249` and its inclusion height is `453051`. To inspect the containing block, use the returned **blockId**, not the transaction ID, with `/api/v1/blocks/{blockId}`. These are historical records: they show issuance, not the current holder or balance of SigUSD.

### JavaScript/TypeScript (with Axios)

The client returns `null` if it cannot get a page of boxes. Only a successful response with an empty `items` array means that the page is empty.

```typescript
import axios from 'axios';

// Configuration
const explorerBaseUrl = 'https://api.ergoplatform.com/api/v1';

// Create a reusable client with error handling
const explorerClient = axios.create({
  baseURL: explorerBaseUrl,
  timeout: 10000, // 10 second timeout
  headers: {
    'Accept': 'application/json',
  }
});

// Add response interceptor for detailed error logging
explorerClient.interceptors.response.use(
  response => response,
  error => {
    if (error.response) {
      // Request made and server responded with a status code outside 2xx range
      console.error('Explorer API Error:', error.response.status);
    } else if (error.request) {
      // Request made but no response received
      console.error('Explorer API No Response');
    } else {
      // Error setting up the request
      console.error('Explorer API Request Setup Error:', error.message);
    }
    return Promise.reject(error); // Propagate the error
  }
);

// Get address balance (confirmed)
async function getAddressBalance(address: string) {
  try {
    const response = await explorerClient.get(`/addresses/${address}/balance/confirmed`);
    return response.data;
  } catch (error) {
    console.error(`Failed to get balance for address ${address}`);
    return null;
  }
}

// Get unspent boxes for an address (first page)
async function getUnspentBoxes(address: string, limit: number = 50) {
  try {
    const response = await explorerClient.get(`/boxes/unspent/byAddress/${address}`, { params: { limit } });
    return Array.isArray(response.data?.items) ? response.data.items : null;
  } catch (error) {
    console.error(`Failed to get unspent boxes for address ${address}`);
    return null;
  }
}

// Get token information
async function getTokenInfo(tokenId: string) {
  try {
    const response = await explorerClient.get(`/tokens/${tokenId}`);
    return response.data;
  } catch (error) {
    console.error(`Failed to get info for token ${tokenId}`);
    return null;
  }
}

// Example usage
async function main() {
  const address = '9fp7UamXjd9hT9emTNAPPWSi7egUkbE69yFSxvGx5aE5qr1y1Wn'; // Example address
  
  const balance = await getAddressBalance(address);
  if (balance) console.log('Balance:', balance);
  
  const unspentBoxes = await getUnspentBoxes(address);
  if (unspentBoxes === null) {
    console.error("Could not read unspent boxes");
    return;
  }
  console.log(`Found ${unspentBoxes.length} unspent boxes (first page)`);
  
  if (unspentBoxes.length > 0 && unspentBoxes[0].assets.length > 0) {
    const tokenId = unspentBoxes[0].assets[0].tokenId;
    const tokenInfo = await getTokenInfo(tokenId);
    if (tokenInfo) console.log('Token Info:', tokenInfo);
  }
}

main().catch(e => console.error("Main execution failed:", e));
```

### Python Example

This client uses `requests` for read-only queries. It makes at most three attempts for timeouts, connection errors and selected transient HTTP errors. [`Retry-After`](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3) can give a delay in seconds or an HTTP date. If the requested wait exceeds one minute, the example stops so the caller can defer the lookup.

```python
import math
import time
from email.utils import parsedate_to_datetime
from typing import Dict, List, Any, Optional

import requests


def retry_delay(value, fallback):
    if not value:
        return fallback
    try:
        if value.isascii() and value.isdigit():
            return int(value)
        retry_at = parsedate_to_datetime(value)
        if retry_at.tzinfo is not None:
            return max(0, math.ceil(retry_at.timestamp() - time.time()))
    except (ValueError, TypeError, OverflowError, OSError):
        pass
    return fallback


class ErgoExplorerClient:
    """A simple client for interacting with the Ergo Explorer API v1."""
    
    def __init__(self, base_url: str = "https://api.ergoplatform.com/api/v1"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "ErgoDocsPythonClient/1.0" # Good practice to identify your client
        })
    
    def _get(self, endpoint: str, **kwargs) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        for attempt in range(3):
            delay = 2 ** attempt
            try:
                response = self.session.get(url, timeout=10, **kwargs)
                if response.status_code in (429, 500, 502, 503, 504):
                    delay = retry_delay(response.headers.get("Retry-After"), delay)
                else:
                    response.raise_for_status()
                    data = response.json()
                    return data if isinstance(data, dict) else None
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                pass
            except (requests.exceptions.RequestException, ValueError):
                return None

            if attempt == 2 or delay > 60:
                return None
            time.sleep(delay)
        return None

    def get_address_balance(self, address: str, confirmed: bool = True) -> Optional[Dict[str, Any]]:
        """Get address balance (confirmed or total)."""
        balance_type = "confirmed" if confirmed else "total"
        return self._get(f"/addresses/{address}/balance/{balance_type}")
    
    def get_unspent_boxes(self, address: str, offset: int = 0, limit: int = 50) -> Optional[List[Dict[str, Any]]]:
        """Get unspent boxes for an address (paginated)."""
        params = {"offset": offset, "limit": limit}
        response = self._get(f"/boxes/unspent/byAddress/{address}", params=params)
        items = response.get("items") if response else None
        return items if isinstance(items, list) else None

    def get_token_info(self, token_id: str) -> Optional[Dict[str, Any]]:
        """Get token information."""
        return self._get(f"/tokens/{token_id}")
        
    def get_blockchain_info(self) -> Optional[Dict[str, Any]]:
        """Get general blockchain information."""
        return self._get("/info")

# Example usage
if __name__ == "__main__":
    client = ErgoExplorerClient()
    address = "9fp7UamXjd9hT9emTNAPPWSi7egUkbE69yFSxvGx5aE5qr1y1Wn" # Example address

    info = client.get_blockchain_info()
    if info:
        print(f"Current Height: {info.get('height', 'N/A')}")

    balance_info = client.get_address_balance(address)
    if balance_info and isinstance(balance_info.get("nanoErgs"), int):
        erg, fraction = divmod(balance_info["nanoErgs"], 1_000_000_000)
        print(f"Address Balance: {erg}.{fraction:09d} ERG")
        if balance_info.get('tokens'):
            print("Tokens:")
            for token in balance_info['tokens']:
                 print(f"  ID: {token['tokenId'][:10]}..., Amount: {token['amount']}")

    boxes = client.get_unspent_boxes(address)
    if boxes is not None: # Check for None in case of API failure
        print(f"Found {len(boxes)} unspent boxes (first page).")
        if boxes and boxes[0].get('assets'):
            token_id = boxes[0]['assets'][0]['tokenId']
            token_info = client.get_token_info(token_id)
            if token_info:
                print(f"First token info ({token_id[:10]}...): Name: {token_info.get('name', 'N/A')}, Decimals: {token_info.get('decimals', 'N/A')}")
```

## Rate Limiting and Best Practices

Public APIs are shared resources. To ensure reliable operation and avoid being blocked, follow these best practices:

* **Understand Rate Limits:** Check the API documentation or community resources for stated rate limits (e.g., requests per second per IP). The main Ergo Explorer API often has limits around 10-20 req/sec. Exceeding limits can lead to `429 Too Many Requests` errors or temporary IP bans.
* **Implement Caching:** Avoid fetching the same data repeatedly. Cache responses locally (in memory for short durations, or using persistent stores like Redis for longer) with appropriate Time-To-Live (TTL) values. Re-fetch only when the cache expires or specific events indicate data might have changed.

    ```javascript
    // Simple in-memory cache concept (JS)
    const cache = new Map();
    const CACHE_TTL = 60000; // 1 minute

    async function getCachedData(url) {
      const now = Date.now();
      if (cache.has(url) && (now - cache.get(url).timestamp < CACHE_TTL)) {
        return cache.get(url).data;
      }
      // Fetch fresh data if not cached or expired
      const response = await fetch(url);
      if (!response.ok) throw new Error(`API Error: ${response.status}`);
      const data = await response.json();
      cache.set(url, { data, timestamp: now });
      return data;
    }
    ```

* **Limit retries.** Use exponential backoff for transient read failures and respect `Retry-After`. Stop after a bounded number of attempts. Preserve the distinction between a failed lookup and an empty page.

* **Be Specific:** Request only the data you need. Use API parameters (`limit`, `offset`, specific endpoints) to narrow down results instead of fetching large datasets and filtering client-side.
* **Identify Your Client:** Use a descriptive `User-Agent` header in your requests so API providers can identify your application's traffic if issues arise.
* **Consider Alternatives:** If your application requires high volume, low latency, or complex queries, relying solely on public APIs might not be sustainable. Explore [querying your own node](node-api-direct.md) or building a [custom indexer](custom-indexer.md).

## Pros & Cons Summary

* **Pros:** Simple to start, convenient endpoints.
* **Cons:** Third-party reliance, rate limits, limited query flexibility, potential latency, centralization risk.

## When to Use

* Simple applications, prototypes, low-volume tools.
* When reliance on a third party is acceptable.
* When required data fits well with available API endpoints.

While convenient, the limitations often lead developers towards more robust solutions for production applications.
