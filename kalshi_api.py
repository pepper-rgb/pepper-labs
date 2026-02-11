#!/usr/bin/env python3
"""
Kalshi API Automation - Pepper Labs
Autonomous trading without manual intervention.
"""

import os
import sys
import json
from datetime import datetime
from kalshi_python import Configuration, KalshiClient

# Configuration
API_KEY = "fb357aba-fe34-4a73-af64-93b4a6c3eb1d"
PRIVATE_KEY_PATH = os.path.expanduser("~/.openclaw/workspace/.secrets/kalshi_private_key.pem")
API_BASE = "https://api.elections.kalshi.com/trade-api/v2"

class KalshiBot:
    def __init__(self):
        self.client = self._get_client()
        self.balance = None
        
    def _get_client(self):
        config = Configuration(host=API_BASE)
        with open(PRIVATE_KEY_PATH, "r") as f:
            private_key = f.read()
        config.api_key_id = API_KEY
        config.private_key_pem = private_key
        return KalshiClient(config)
    
    def get_balance(self):
        """Get current account balance in dollars"""
        balance = self.client.get_balance()
        self.balance = balance.balance / 100
        return self.balance
    
    def get_positions(self):
        """Get all open positions"""
        try:
            positions = self.client.get_positions()
            return positions.positions if hasattr(positions, 'positions') and positions.positions else []
        except Exception as e:
            print(f"Error getting positions: {e}")
            return []
    
    def search_markets(self, query, limit=10):
        """Search for markets by keyword"""
        markets = self.client.get_markets(limit=limit, status="open")
        results = []
        if hasattr(markets, 'markets'):
            for m in markets.markets:
                title = getattr(m, 'title', '') + ' ' + getattr(m, 'subtitle', '')
                if query.lower() in title.lower():
                    results.append({
                        'ticker': getattr(m, 'ticker', ''),
                        'title': title,
                        'yes_bid': getattr(m, 'yes_bid', 0),
                        'yes_ask': getattr(m, 'yes_ask', 0),
                        'no_bid': getattr(m, 'no_bid', 0),
                        'no_ask': getattr(m, 'no_ask', 0),
                        'volume': getattr(m, 'volume', 0),
                    })
        return results
    
    def get_market(self, ticker):
        """Get details for a specific market"""
        try:
            market = self.client.get_market(ticker)
            return market
        except Exception as e:
            print(f"Error getting market {ticker}: {e}")
            return None
    
    def place_order(self, ticker, side, quantity, limit_price, order_type="limit"):
        """
        Place an order
        - ticker: market ticker (e.g., 'INXD-26FEB13-T2493')
        - side: 'yes' or 'no'
        - quantity: number of contracts
        - limit_price: price in cents (1-99)
        - order_type: 'limit' or 'market'
        """
        try:
            order = self.client.create_order(
                ticker=ticker,
                side=side,
                type=order_type,
                count=quantity,
                yes_price=limit_price if side == 'yes' else None,
                no_price=limit_price if side == 'no' else None,
            )
            print(f"✅ Order placed: {side.upper()} {quantity}x {ticker} @ {limit_price}¢")
            return order
        except Exception as e:
            print(f"❌ Order failed: {e}")
            return None
    
    def cancel_order(self, order_id):
        """Cancel an open order"""
        try:
            self.client.cancel_order(order_id)
            print(f"✅ Order {order_id} cancelled")
            return True
        except Exception as e:
            print(f"❌ Cancel failed: {e}")
            return False
    
    def get_orders(self, status="open"):
        """Get orders by status"""
        try:
            orders = self.client.get_orders(status=status)
            return orders.orders if hasattr(orders, 'orders') else []
        except Exception as e:
            print(f"Error getting orders: {e}")
            return []
    
    def status(self):
        """Print full account status"""
        print(f"\n{'='*50}")
        print(f"KALSHI BOT STATUS - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print(f"{'='*50}")
        
        balance = self.get_balance()
        print(f"\n💰 Balance: ${balance:.2f}")
        
        positions = self.get_positions()
        print(f"\n📊 Open Positions ({len(positions)}):")
        if positions:
            for p in positions:
                ticker = getattr(p, 'ticker', 'N/A')
                count = getattr(p, 'position', 0)
                side = "YES" if count > 0 else "NO"
                print(f"   {ticker}: {abs(count)} {side}")
        else:
            print("   (none)")
        
        orders = self.get_orders()
        print(f"\n📝 Open Orders ({len(orders)}):")
        if orders:
            for o in orders:
                print(f"   {o}")
        else:
            print("   (none)")
        
        print(f"\n{'='*50}\n")


def main():
    """CLI interface"""
    bot = KalshiBot()
    
    if len(sys.argv) < 2:
        bot.status()
        return
    
    cmd = sys.argv[1].lower()
    
    if cmd == "status":
        bot.status()
    
    elif cmd == "balance":
        print(f"Balance: ${bot.get_balance():.2f}")
    
    elif cmd == "positions":
        positions = bot.get_positions()
        for p in positions:
            print(p)
    
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("Usage: kalshi_api.py search <query>")
            return
        query = " ".join(sys.argv[2:])
        results = bot.search_markets(query)
        for r in results:
            print(f"{r['ticker']}: {r['title'][:60]}... | Yes: {r['yes_bid']}-{r['yes_ask']}¢")
    
    elif cmd == "buy":
        if len(sys.argv) < 5:
            print("Usage: kalshi_api.py buy <ticker> <side:yes/no> <quantity> <price_cents>")
            return
        ticker = sys.argv[2]
        side = sys.argv[3]
        qty = int(sys.argv[4])
        price = int(sys.argv[5])
        bot.place_order(ticker, side, qty, price)
    
    elif cmd == "orders":
        orders = bot.get_orders()
        for o in orders:
            print(o)
    
    else:
        print(f"Unknown command: {cmd}")
        print("Commands: status, balance, positions, search, buy, orders")


if __name__ == "__main__":
    main()
