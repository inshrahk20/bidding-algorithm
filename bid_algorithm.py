import random
from statistics import mean
from concurrent.futures import ThreadPoolExecutor

class AuctionManager:
    def __init__(self, budget, priority_list, quantities, passkey, team_name, team_number):
        self.budget = budget
        self.priority_list = priority_list
        self.quantities = quantities
        self.auction_data = []
        self.winning_items = []
        self.passkey = passkey
        self.team_name = team_name
        self.team_number = team_number

    def fetch_auction_data(self, api_url):
        self.auction_data = [
            {"auction_id": 1, "Item": "Bamboo", "winningBid": 1200, "bids": [{"bid": 1100, "prediction": "Bamboo"}]},
            {"auction_id": 2, "Item": "Tyre Tube", "winningBid": 900, "bids": [{"bid": 800, "prediction": "Tyre Tube"}]},
            {"auction_id": 3, "Item": "Oars", "winningBid": 700, "bids": [{"bid": 600, "prediction": "Oars"}]},
            {"auction_id": 4, "Item": "String Rope", "winningBid": 500, "bids": [{"bid": 450, "prediction": "String Rope"}]},
            {"auction_id": 5, "Item": "Plastic Drum", "winningBid": 1300, "bids": [{"bid": 1200, "prediction": "Plastic Drum"}]},
        ]
        print("✅ Auction data loaded successfully.")

    def calculate_bid(self, item):
        priority_items = {
            "Bamboo": {"priority": 5, "base_bid": 1500},
            "Tyre Tube": {"priority": 4, "base_bid": 1000},
            "String Rope": {"priority": 3, "base_bid": 500},
            "Oars": {"priority": 2, "base_bid": 800},
            "Plastic Drum": {"priority": 1, "base_bid": 1200}
        }
        if item not in priority_items:
            return 0
        item_info = priority_items[item]
        priority = item_info["priority"]
        base_bid = item_info["base_bid"]
        owned_qty = self.quantities.get(item, 0)
        if owned_qty <= 0:
            return 0
        total_winning_bids = [a["winningBid"] for a in self.auction_data if a["Item"] == item]
        avg_price = mean(total_winning_bids) if total_winning_bids else 0
        budget_factor = min(self.budget / 10000, 1)
        priority_factor = priority / 5
        randomness = random.randint(-100, 200)
        bid = base_bid + int(base_bid * priority_factor * budget_factor * 0.5) + randomness
        if avg_price > 0:
            bid = max(bid, avg_price + random.randint(-50, 150))
        if bid > self.budget:
            bid = self.budget
        return max(bid, base_bid)

    def place_bid(self, api_url, auction_id, bid_amount):
        print(f"💰 Bid placed: Auction ID {auction_id}, Bid Amount {bid_amount}")

    def update_budget_and_priority(self, auction_result):
        for auction in auction_result:
            if auction.get("winningTeam") == self.team_name:
                self.budget -= auction["winningBid"]
                self.winning_items.append(auction["Item"])
        for item in self.winning_items:
            if item in self.priority_list:
                self.quantities[item] -= 1
                if self.quantities[item] <= 0:
                    self.priority_list.remove(item)

    def process_auction(self, auction):
        item = auction["Item"]
        auction_id = auction["auction_id"]
        bid = self.calculate_bid(item)
        self.place_bid("", auction_id, bid)
        return auction_id, bid

def main():
    budget = int(input("Enter your budget: "))
    team_name = input("Enter your team name: ")
    team_number = int(input("Enter your team number: "))
    passkey = input("Enter your passkey: ")

    auction_manager = AuctionManager(
        budget=budget,
        priority_list=["Bamboo", "Tyre Tube", "Oars", "String Rope"],
        quantities={"Bamboo": 3, "Tyre Tube": 3, "Oars": 2, "String Rope": 2, "Plastic Drum": 1},
        passkey=passkey,
        team_name=team_name,
        team_number=team_number
    )

    auction_manager.fetch_auction_data("")

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(auction_manager.process_auction, auction) for auction in auction_manager.auction_data]
        for future in futures:
            auction_id, bid = future.result()
            print(f"✅ Final bid for Auction ID {auction_id}: {bid}")

    auction_results = [
        {"auction_id": 1, "Item": "Bamboo", "winningTeam": team_name, "winningBid": 2000},
        {"auction_id": 2, "Item": "Tyre Tube", "winningTeam": team_name, "winningBid": 1300},
        {"auction_id": 3, "Item": "Oars", "winningTeam": "Other Team", "winningBid": 900},
        {"auction_id": 4, "Item": "String Rope", "winningTeam": team_name, "winningBid": 700},
        {"auction_id": 5, "Item": "Plastic Drum", "winningTeam": "Other Team", "winningBid": 1400},
    ]

    auction_manager.update_budget_and_priority(auction_results)
    print(f"🔥 Remaining budget: {auction_manager.budget}")
    print(f"🏆 Won items: {auction_manager.winning_items}")

if __name__ == "__main__":
    main()
print("dearest inshrah u r funny af")