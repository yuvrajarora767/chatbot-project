"""Train Nova from Cornell Movie-Dialogs Corpus files.

Download the corpus from https://www.cs.cornell.edu/~cristian/Cornell_Movie-Dialogs_Corpus.html,
extract it, then run: python scripts/train_cornell.py /path/to/cornell\n"""
import ast
import sys
from pathlib import Path

from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer


def load_pairs(folder):
    lines = {}
    with (folder / "movie_lines.txt").open(encoding="iso-8859-1") as file:
        for row in file:
            fields = row.rstrip("\n").split(" +++$+++ ")
            if len(fields) == 5:
                lines[fields[0]] = fields[4]

    conversations = []
    with (folder / "movie_conversations.txt").open(encoding="iso-8859-1") as file:
        for row in file:
            fields = row.rstrip("\n").split(" +++$+++ ")
            if len(fields) != 4:
                continue
            ids = ast.literal_eval(fields[3])
            utterances = [lines[item] for item in ids if item in lines]
            if len(utterances) > 1:
                conversations.append(utterances)
    return conversations


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/cornell movie-dialogs corpus")
    conversations = load_pairs(folder)
    bot = ChatBot("Nova", database_uri="sqlite:///nova.sqlite3")
    trainer = ListTrainer(bot)
    for conversation in conversations:
        trainer.train(conversation)
    print(f"Trained Nova on {len(conversations)} conversations.")


if __name__ == "__main__":
    main()
