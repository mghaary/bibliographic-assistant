"""Interface en ligne de commande.

  python main.py ingest            # indexe les PDF de data/pdfs
  python main.py ask "question"    # pose une question
  python main.py chat              # mode conversation
"""
import argparse

from biblio import rag


def print_result(res):
    print("\n" + res["answer"] + "\n")
    print("Sources :")
    for s in res["sources"]:
        print(f"  [{s['ref']}] {s['source']}, p.{s['page']}  (similarite {s['score']})")
    print()


def main():
    p = argparse.ArgumentParser(description="Assistant de recherche bibliographique")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest")
    a = sub.add_parser("ask"); a.add_argument("question")
    sub.add_parser("chat")
    args = p.parse_args()

    if args.cmd == "ingest":
        meta = rag.ingest()
        print(f"Index cree : {meta['n_pdf']} PDF, {meta['n_chunks']} passages, dim={meta['dim']}")
    elif args.cmd == "ask":
        print_result(rag.Assistant().ask(args.question))
    else:
        bot = rag.Assistant()
        print("Mode chat (tapez 'q' pour quitter)")
        while True:
            q = input("\nQuestion > ").strip()
            if q.lower() in {"q", "quit", "exit"}:
                break
            if q:
                print_result(bot.ask(q))


if __name__ == "__main__":
    main()
