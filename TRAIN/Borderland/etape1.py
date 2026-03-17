import argparse
import time
from joblib import Memory

# Configuration du cache
cache_dir = './cache'
memory = Memory(cache_dir, verbose=0)

@memory.cache
def compute_multiplication(val1: int, val2: int) -> int:
    """Simule une opération NLP coûteuse."""
    time.sleep(1) # Simule un calcul long lors du premier passage
    return val1 * val2

def main():
    # Création du parseur CLI
    parser = argparse.ArgumentParser(description="Moteur NLP Through the Looking-Glass")
    
    # Ajout d'un argument factice pour l'exemple (à remplacer par --lexdiv plus tard)
    parser.add_argument('--calc', nargs=2, type=int, help="Multiplie deux nombres avec cache")
    
    args = parser.parse_args()

    # Logique d'exécution
    if args.calc:
        val1, val2 = args.calc
        start = time.perf_counter()
        
        result = compute_multiplication(val1, val2)
        
        elapsed_time = time.perf_counter() - start
        print(f"Résultat : {result} ---- TEMPS : {elapsed_time:.4f}s")
    else:
        # Gère le cas où l'utilisateur ne tape aucune option valide
        parser.print_help()

if __name__ == "__main__":
    main()