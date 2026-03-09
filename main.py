from ingest import ingest_gita, ingest_gospelOfJohn
from standardize import standardize_gita, standardize_gospelOfJohn
from build_dataset import build_dataset_gita, build_dataset_gospelOfJohn


def ingest_all():
    ingest_gita.main()
    ingest_gospelOfJohn.main()

def standardize_all():
    standardize_gita.main()
    standardize_gospelOfJohn.main()

def build_dataset_all():
    build_dataset_gita.main()
    build_dataset_gospelOfJohn.main()

def main():

    ingest_all()
    standardize_all()
    build_dataset_all()

    

if __name__ == "__main__":
    main()