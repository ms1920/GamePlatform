"""Database Administration Tool"""
from utils import db

def main_menu():
    print("\n" + "="*50)
    print("GAME PLATFORM DATABASE ADMIN")
    print("="*50)
    print("1.  View all players")
    print("2.  View all scores")
    print("3.  View player details")
    print("4.  Search players")
    print("5.  Add new player")
    print("6.  Update player name")
    print("7.  Delete player")
    print("8.  Add score")
    print("9.  Update score")
    print("10. Delete score")
    print("11. View statistics")
    print("12. Reset all scores (keep players)")
    print("13. DELETE ALL DATA (DANGER!)")
    print("0.  Exit")
    print("="*50)

def view_all_players():
    players = db.get_all_players()
    print("\n=== ALL PLAYERS ===")
    for player_id, name in players:
        print(f"ID: {player_id}, Name: {name}")
    print(f"\nTotal: {len(players)} players")

def view_all_scores():
    scores = db.get_all_scores()
    print("\n=== ALL SCORES ===")
    for score_id, name, game, score in scores:
        print(f"ID: {score_id}, {name} - {game}: {score}")
    print(f"\nTotal: {len(scores)} scores")

def view_player_details():
    player_id = int(input("Enter player ID: "))
    player = db.get_player_by_id(player_id)
    if player:
        print(f"\nPlayer: {player[1]} (ID: {player[0]})")
        scores = db.get_player_scores(player_id)
        print("\nScores:")
        for game, score in scores:
            print(f"  {game}: {score}")
    else:
        print("Player not found!")

def search_players():
    term = input("Enter search term: ")
    results = db.search_players(term)
    print(f"\n=== SEARCH RESULTS for '{term}' ===")
    for player_id, name in results:
        print(f"ID: {player_id}, Name: {name}")

def add_player():
    name = input("Enter player name: ")
    player_id = db.create_player(name)
    if player_id:
        print(f"Player created with ID: {player_id}")
    else:
        print("Player name already exists!")

def update_player():
    player_id = int(input("Enter player ID: "))
    new_name = input("Enter new name: ")
    if db.update_player_name(player_id, new_name):
        print("Player updated successfully!")
    else:
        print("Update failed! (Name might already exist)")

def delete_player():
    player_id = int(input("Enter player ID to delete: "))
    confirm = input(f"Are you sure? This will delete all scores too! (yes/no): ")
    if confirm.lower() == 'yes':
        if db.delete_player(player_id):
            print("Player deleted successfully!")
        else:
            print("Player not found!")

def add_score():
    player_id = int(input("Enter player ID: "))
    game = input("Enter game (snake/pong/space_shooter/breakout): ")
    score = int(input("Enter score: "))
    score_id = db.create_score(player_id, game, score)
    print(f"Score added with ID: {score_id}")

def update_score():
    score_id = int(input("Enter score ID: "))
    new_score = int(input("Enter new score: "))
    if db.update_score(score_id, new_score):
        print("Score updated!")
    else:
        print("Score not found!")

def delete_score():
    score_id = int(input("Enter score ID to delete: "))
    if db.delete_score(score_id):
        print("Score deleted!")
    else:
        print("Score not found!")

def view_statistics():
    print("\n=== DATABASE STATISTICS ===")
    print(f"Total Players: {db.get_player_count()}")
    print(f"Total Games Played: {db.get_total_games_played()}")
    
    top = db.get_top_player()
    if top:
        print(f"Top Player: {top[0]} (Total Score: {top[1]})")
    
    print("\n=== GAME STATISTICS ===")
    for game in ['snake', 'pong', 'space_shooter', 'breakout']:
        stats = db.get_game_statistics(game)
        if stats and stats[0] > 0:
            print(f"\n{game.upper()}:")
            print(f"  Total Plays: {stats[0]}")
            print(f"  Average Score: {stats[1]:.2f}")
            print(f"  Max Score: {stats[2]}")
            print(f"  Min Score: {stats[3]}")

def reset_scores():
    confirm = input("Delete ALL scores? (yes/no): ")
    if confirm.lower() == 'yes':
        count = db.delete_all_scores()
        print(f"Deleted {count} scores!")

def delete_all():
    confirm = input("DELETE EVERYTHING? (type 'DELETE ALL'): ")
    if confirm == 'DELETE ALL':
        db.delete_all_data()
        print("All data deleted!")

if __name__ == "__main__":
    db.setup()
    
    while True:
        main_menu()
        choice = input("\nEnter choice: ")
        
        if choice == '0':
            break
        elif choice == '1':
            view_all_players()
        elif choice == '2':
            view_all_scores()
        elif choice == '3':
            view_player_details()
        elif choice == '4':
            search_players()
        elif choice == '5':
            add_player()
        elif choice == '6':
            update_player()
        elif choice == '7':
            delete_player()
        elif choice == '8':
            add_score()
        elif choice == '9':
            update_score()
        elif choice == '10':
            delete_score()
        elif choice == '11':
            view_statistics()
        elif choice == '12':
            reset_scores()
        elif choice == '13':
            delete_all()
        
        input("\nPress Enter to continue...")
