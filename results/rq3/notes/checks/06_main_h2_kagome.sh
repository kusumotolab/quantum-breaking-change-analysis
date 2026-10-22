set -e
cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2
cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2
