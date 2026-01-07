import random
from typing import Dict, Any
from google.adk import Agent
from google.adk.models import Gemini


# GAME STATE
game_state = {
    "round": 1,
    "user_score": 0,
    "bot_score": 0,
    "user_bomb_used": False,
    "bot_bomb_used": False,
    "history": []
}

VALID_MOVES = ["rock", "paper", "scissors", "bomb"]


# TOOL 1: VALIDATE MOVE
def validate_move(move: str, player: str) -> Dict[str, Any]:
    move = move.lower().strip()

    if move not in VALID_MOVES:
        return {"valid": False, "reason": "Invalid move"}

    if move == "bomb":
        if player == "user" and game_state["user_bomb_used"]:
            return {"valid": False, "reason": "User bomb already used"}
        if player == "bot" and game_state["bot_bomb_used"]:
            return {"valid": False, "reason": "Bot bomb already used"}

    return {"valid": True, "move": move}


# TOOL 2: RESOLVE ROUND
def resolve_round(user_move: str, bot_move: str) -> Dict[str, Any]:
    if user_move == bot_move:
        return {"winner": "draw"}

    if user_move == "bomb" and bot_move != "bomb":
        return {"winner": "user"}
    if bot_move == "bomb" and user_move != "bomb":
        return {"winner": "bot"}

    rules = {
        "rock": "scissors",
        "scissors": "paper",
        "paper": "rock"
    }

    if rules.get(user_move) == bot_move:
        return {"winner": "user"}

    return {"winner": "bot"}


# TOOL 3: UPDATE GAME STATE
def update_game_state(user_move: str, bot_move: str, winner: str):
    if user_move == "bomb":
        game_state["user_bomb_used"] = True
    if bot_move == "bomb":
        game_state["bot_bomb_used"] = True

    if winner == "user":
        game_state["user_score"] += 1
    elif winner == "bot":
        game_state["bot_score"] += 1

    game_state["history"].append({
        "round": game_state["round"],
        "user_move": user_move,
        "bot_move": bot_move,
        "winner": winner
    })

    game_state["round"] += 1



agent = Agent(
    name="game_referee_agent",
    model=Gemini(model="gemini-1.5-flash"),
    instruction="""
You are a fair AI referee for Rock–Paper–Scissors–Plus.
Explain the rules briefly, validate user moves,
enforce bomb usage only once, track scores,
and end the game automatically after 3 rounds.
"""
)



# GAME LOOP TO PLAY AGAIN AND AGAIN

def run_game():
    print("\n🎮 Rock–Paper–Scissors–Plus")
    print(
        "Rules:\n"
        "• Best of 3 rounds\n"
        "• Moves: rock, paper, scissors, bomb\n"
        "• Bomb can be used once\n"
        "• Invalid input wastes the round\n"
    )

    while game_state["round"] <= 3:
        print(f"\n--- Round {game_state['round']} ---")
        user_input = input("Your move: ")

        user_check = validate_move(user_input, "user")

        if not user_check["valid"]:
            print(f"❌ {user_check['reason']}. Round wasted.")
            update_game_state("invalid", "none", "bot")
            continue

        user_move = user_check["move"]

        bot_move = random.choice(VALID_MOVES)
        bot_check = validate_move(bot_move, "bot")
        bot_move = bot_check["move"]

        result = resolve_round(user_move, bot_move)
        update_game_state(user_move, bot_move, result["winner"])

        print(f"You played: {user_move}")
        print(f"Bot played: {bot_move}")
        print(f"Round winner: {result['winner']}")

    print("\n🏁 Final Result")
    print(f"User score: {game_state['user_score']}")
    print(f"Bot score: {game_state['bot_score']}")

    if game_state["user_score"] > game_state["bot_score"]:
        print("🎉 YOU WIN!")
    elif game_state["bot_score"] > game_state["user_score"]:
        print("🤖 BOT WINS!")
    else:
        print("🤝 DRAW!")

if __name__ == "__main__":
    run_game()
