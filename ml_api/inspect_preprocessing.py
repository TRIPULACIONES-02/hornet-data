from ml_api.services.model_loader import load_model

model = load_model()

preprocessor = model.named_steps["pre"]

print("\n========== TRANSFORMADORES ==========")

for name, transformer, columns in preprocessor.transformers_:
    print(f"\nNombre: {name}")
    print(f"Tipo: {type(transformer).__name__}")
    print(f"Columnas: {columns}")

    if hasattr(transformer, "steps"):
        print("Pasos internos:")
        for step_name, step in transformer.steps:
            print(f"  - {step_name}: {type(step).__name__}")

    if hasattr(transformer, "categories_"):
        print("Categorías:")
        for column, categories in zip(columns, transformer.categories_):
            print(f"  - {column}: {categories}")

print("\n========== VARIABLES ORIGINALES ==========")

for feature in model.feature_names_in_:
    print(feature)