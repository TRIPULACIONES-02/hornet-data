"""Generate the Hornetsecurity CSV from the parameter JSON, without network access."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import re
import unicodedata
import numpy as np
import pandas as pd
from faker import Faker


def choose(rng, probabilities, count):
    values = list(probabilities)
    weights = np.array(list(probabilities.values()), dtype=float)
    return rng.choice(values, size=count, p=weights / weights.sum())


def build_base(parameters, options, count, seed):
    rng = np.random.default_rng(seed)
    fake = Faker(options['locale'])
    fake.seed_instance(seed)
    names = [fake.unique.company() for _ in range(count)]
    domains, seen = [], set()
    for name in names:
        stem = re.sub(r'\s+S\.[A-Za-z.]*$', '', name)
        stem = unicodedata.normalize('NFKD', stem).encode('ascii', 'ignore').decode().lower()
        stem = re.sub(r'\b(y|e|de|del|la|las|los|el|asociados)\b', ' ', stem)
        stem = re.sub(r'[^a-z0-9]', '', stem)[:25] or 'empresa'
        domain, suffix = stem + '.es', 1
        while domain in seen:
            domain = f'{stem}{suffix}.es'
            suffix += 1
        seen.add(domain)
        domains.append(domain)
    df = pd.DataFrame({'empresa_id': range(1, count+1), 'nombre': names, 'dominio': domains})
    pairs = pd.DataFrame(parameters['pesos_ccaa_sector'])
    indices = rng.choice(len(pairs), size=count, p=pairs['peso']/pairs['peso'].sum())
    df['ccaa'] = pairs['ccaa'].to_numpy()[indices]
    df['sector'] = pairs['sector'].to_numpy()[indices]
    for column in ('provincia', 'municipio'):
        df[column] = ''
    for column in ('lat', 'lon'):
        df[column] = 0.0
    for region, indices in df.groupby('ccaa').groups.items():
        towns = pd.DataFrame(parameters['municipios_por_ccaa'][region])
        population = towns['poblacion'].to_numpy(dtype=float)
        sampled = towns.iloc[rng.choice(len(towns), size=len(indices), p=population/population.sum())]
        for column in ('provincia', 'municipio', 'lat', 'lon'):
            df.loc[indices, column] = sampled[column].to_numpy()
    for column in ('lat', 'lon'):
        df[column] = (df[column] + rng.normal(0, options['sigma_coordenadas'], count)).round(5)
    employees = np.arange(parameters['empleados_min'], parameters['empleados_max']+1)
    weights = np.linspace(options['peso_empleados_min'], options['peso_empleados_max'], len(employees))
    df['num_empleados'] = rng.choice(employees, size=count, p=weights/weights.sum())
    sales_per_employee = df['sector'].map(parameters['facturacion_por_empleado_eur'])
    variation = rng.lognormal(0, parameters['facturacion_sigma_lognormal'], count)
    df['facturacion_eur'] = (df['num_empleados']*sales_per_employee*variation).round(-3).astype(int)
    df['proveedor_correo'] = choose(rng, parameters['p_proveedor_correo'], count)
    mail_weights = parameters['p_proveedor_correo']
    m365_weight = mail_weights.get('M365', 0)/sum(mail_weights.values())
    windows_m365 = options['p_windows_si_m365']
    windows_other = (parameters['p_usa_windows']-m365_weight*windows_m365)/(1-m365_weight) if m365_weight < 1 else windows_m365
    if not 0 <= windows_other <= 1:
        raise ValueError('Los parámetros de correo y Windows implican una probabilidad fuera de 0–1.')
    windows = np.where(df['proveedor_correo']=='M365', windows_m365, windows_other)
    df['usa_windows'] = rng.random(count) < windows
    df['competidor_correo'] = choose(rng, parameters['p_competidor_correo'], count)
    for name in ('tiene_backup','formacion_ciber','incidente_previo'):
        df[name] = rng.random(count) < parameters['p_'+name]
    df['sector_nis2'] = df['sector'].isin(parameters['sectores_nis2'])
    return df


def stratification_weights(df, parameters, fields):
    strata = list(df[fields].itertuples(index=False,name=None))
    counts = Counter(strata)
    targets = {tuple(row[key] for key in fields):row['peso'] for row in parameters['pesos_ccaa_sector']}
    unmatched = counts.keys()-targets.keys()
    if unmatched:
        raise ValueError(f'Cruces CCAA × sector sin peso en JSON: {sorted(unmatched)}')
    covered = sum(targets[key] for key in counts)
    return [len(df)*targets[key]/covered/counts[key] for key in strata]


def allocate_counts(probabilities, count):
    expected = [p*count for p in probabilities]
    allocated = [int(x) for x in expected]
    remainder = count-sum(allocated)
    order = sorted(range(len(expected)), key=lambda i: expected[i]-allocated[i], reverse=True)
    for i in order[:remainder]:
        allocated[i] += 1
    return allocated


def calibrate(labels, weights, probabilities, allowed, iterations, seed):
    """Improve weighted totals by exchanging labels without changing their counts."""
    rng = random.Random(seed)
    sums = defaultdict(float)
    for label, weight in zip(labels, weights):
        sums[label] += weight
    targets = {label:sum(weights)*p for label,p in probabilities.items()}
    for _ in range(iterations):
        i,j = rng.randrange(len(labels)),rng.randrange(len(labels))
        a,b = labels[i],labels[j]
        change = weights[j]-weights[i]
        if a==b or change==0 or not allowed(i,b) or not allowed(j,a):
            continue
        error_a,error_b = sums[a]-targets[a],sums[b]-targets[b]
        if change*(error_a-error_b+change)<-1e-12:
            labels[i],labels[j] = b,a
            sums[a] += change
            sums[b] -= change
    return labels


def dns_profiles(df, weights, settings, rng):
    dns = settings['dns']
    profiles = dns['perfiles']
    probability = [p['frecuencia']/sum(x['frecuencia'] for x in profiles) for p in profiles]
    counts = allocate_counts(probability,len(df))
    microsoft = {k for k,p in enumerate(profiles) if any(p['valores'][key] is True for key in dns['senales_microsoft'])}
    eligible = {i for i,provider in enumerate(df['proveedor_correo']) if provider==dns['proveedor_compatible']}
    positive = [k for k in microsoft for _ in range(counts[k])]
    if len(positive)>len(eligible):
        raise ValueError('La base tiene menos filas M365 que perfiles DNS Microsoft requeridos.')
    remaining = [k for k in range(len(profiles)) if k not in microsoft for _ in range(counts[k])]
    rng.shuffle(positive)
    rng.shuffle(remaining)
    indices = set(rng.sample(sorted(eligible),len(positive)))
    labels = [positive.pop() if i in indices else remaining.pop() for i in range(len(df))]
    labels = calibrate(labels,weights,dict(enumerate(probability)),lambda i,k: k not in microsoft or i in eligible,
                       settings['ponderacion']['iteraciones_calibracion'],settings['semillas']['calibracion_dns'])
    return pd.DataFrame.from_records([profiles[k]['valores'] for k in labels], columns=dns['columnas'])


def cloud_profiles(df, weights, settings, rng):
    cloud = settings['cloud']
    required = {i for i,p in enumerate(df['proveedor_correo']) if p in cloud['proveedores_ancla_cloud']}
    n_cloud = max(len(required),round(cloud['p_cloud']*len(df)))
    use_cloud = required | set(rng.sample(sorted(set(range(len(df)))-required),n_cloud-len(required)))
    use_office = set(rng.sample(sorted(use_cloud),round(n_cloud*cloud['p_ofimatica_si_cloud'])))
    categories = [2 if i in use_office else 1 if i in use_cloud else 0 for i in range(len(df))]
    p_cloud,p_office = n_cloud/len(df),cloud['p_ofimatica_si_cloud']
    return calibrate(categories,weights,{0:1-p_cloud,1:p_cloud*(1-p_office),2:p_cloud*p_office},
                     lambda i,k:k!=0 or i not in required,settings['ponderacion']['iteraciones_calibracion'],
                     settings['semillas']['calibracion_cloud'])


def enrich(df, parameters):
    settings = parameters['ampliacion_hornetsecurity']
    rng = random.Random(settings['semillas']['ampliacion'])
    columns = settings['columnas_csv']
    overlap = set(columns) & set(df.columns)
    if overlap:
        raise ValueError(f'La base ya incluye columnas de ampliación: {sorted(overlap)}')
    extra = pd.DataFrame(index=df.index)
    extra['peso_muestral_ccaa_sector'] = weights = stratification_weights(df,parameters,settings['ponderacion']['estratos'])
    pools = {sector:(list(prob),list(prob.values())) for sector,prob in settings['cnae']['distribucion_por_sector'].items()}
    extra['cnae_code'] = [rng.choices(*pools[s])[0] for s in df['sector']]
    extra['facturacion_por_empleado'] = (pd.to_numeric(df['facturacion_eur'])/pd.to_numeric(df['num_empleados'])).round(2)
    security = settings['seguridad']
    vendor = df['competidor_correo']
    extra['proveedor_seguridad_detectado'] = vendor.map(security['categorias'])
    extra['competidor_externo_detectado'] = ~vendor.isin([security['valor_ausente'],security['proveedor_propio']])
    extra['hornetsecurity_detectado'] = vendor==security['proveedor_propio']
    dns = dns_profiles(df,weights,settings,rng)
    for column in dns:
        extra[column] = dns[column].astype('Int64') if column=='num_registros_mx' else dns[column]
    categories = cloud_profiles(df,weights,settings,rng)
    extra['usa_cloud'] = [k>0 for k in categories]
    extra['usa_ofimatica_cloud'] = [k==2 for k in categories]
    rates = settings['tasas']
    nace = df['sector'].map(rates['nace_por_sector'])
    services = df['sector']=='Resto de servicios'
    nace.loc[services] = extra.loc[services,'cnae_code'].str[:2].map(rates['nace_para_resto_servicios_por_division'])
    for column,lookup in rates['por_sector'].items():
        extra[column] = nace.map(lookup)
    for column,value in rates['por_tamano'].items():
        extra[column] = value
    extra['tasa_incidentes_region'] = df['ccaa'].replace(rates['alias_region']).map(rates['incidentes_por_region'])
    extra['tasa_aumento_inversion_ciber_sector'] = df['sector'].map(rates['aumento_inversion_por_sector'])
    return pd.concat([df,extra[columns]],axis=1)


def main():
    directory = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parametros',type=Path,default=directory/'parametros_generador.json')
    parser.add_argument('--salida',type=Path,default=directory/'empresas_sinteticas.csv')
    parser.add_argument('--base',type=Path,help='CSV original opcional de 18 columnas; conserva sus valores y orden.')
    parser.add_argument('--n',type=int,help='Número de filas para generar desde cero.')
    args = parser.parse_args()
    if args.base and args.salida.resolve()==args.base.resolve():
        parser.error('La salida debe ser distinta del CSV de entrada.')
    if args.base and args.n is not None:
        parser.error('--n solo se aplica al generar desde cero.')
    parameters = json.loads(args.parametros.read_text(encoding='utf-8-sig'))
    settings = parameters['ampliacion_hornetsecurity']
    options = settings['opciones_generacion_original']
    count = options['n'] if args.n is None else args.n
    if count < 1:
        parser.error('--n debe ser positivo.')
    df = (pd.read_csv(args.base,dtype=str,keep_default_na=False) if args.base else
          build_base(parameters,options,count,settings['semillas']['generacion_original']))
    if df.empty:
        parser.error('El CSV base está vacío.')
    result = enrich(df,parameters)
    result.to_csv(args.salida,index=False,encoding='utf-8',lineterminator='\r\n')
    print(f'{args.salida} · {len(result)} filas · {len(result.columns)} columnas')


if __name__=='__main__':
    main()





# """
# Generador de empresas sintéticas · Hornetsecurity

# Lee SOLO parametros_generador2.json (sale del notebook sacar_estadisticas.ipynb)
# y crea empresas_sinteticas.csv con 5.000 empresas.

#     pip install numpy pandas faker
#     python generar_empresas.py
# """
# import json
# import re
# import unicodedata

# import numpy as np
# import pandas as pd
# from faker import Faker

# N = 5000
# SEED = 42
# rng = np.random.default_rng(SEED)
# fake = Faker("es_ES")
# Faker.seed(SEED)

# with open("parametros_generador2.json", encoding="utf-8") as f:
#     P = json.load(f)


# def sortear(probs: dict, n: int):
#     """Elige n valores de un diccionario {valor: probabilidad}."""
#     valores = list(probs)
#     p = np.array(list(probs.values()), dtype=float)
#     return rng.choice(valores, size=n, p=p / p.sum())


# # =============================================================================
# # BLOQUE A · Quién es la empresa
# # =============================================================================

# # --- nombre y dominio (Faker) -----------------------------------------------
# def a_dominio(nombre):
#     s = re.sub(r"\s+S\.[A-Za-z.]*$", "", nombre)              # quita S.L., S.A., S.L.N.E...
#     s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
#     s = re.sub(r"\b(y|e|de|del|la|las|los|el|asociados)\b", " ", s)
#     return re.sub(r"[^a-z0-9]", "", s)[:25]

# nombres = [fake.unique.company() for _ in range(N)]
# dominios, vistos = [], {}
# for n in nombres:
#     d = a_dominio(n)
#     vistos[d] = vistos.get(d, -1) + 1
#     dominios.append(f"{d}{vistos[d] or ''}.es")

# df = pd.DataFrame({"empresa_id": range(1, N + 1), "nombre": nombres, "dominio": dominios})

# # --- comunidad autónoma + sector (INE DIRCE) ---------------------------------
# pares = pd.DataFrame(P["pesos_ccaa_sector"])
# idx = rng.choice(len(pares), size=N, p=pares["peso"] / pares["peso"].sum())
# df["ccaa"] = pares["ccaa"].to_numpy()[idx]
# df["sector"] = pares["sector"].to_numpy()[idx]

# # --- municipio, provincia, lat, lon (CNIG, ponderado por población) ----------
# for col in ["provincia", "municipio"]:
#     df[col] = ""
# df["lat"] = 0.0
# df["lon"] = 0.0
# for ccaa, filas in df.groupby("ccaa").groups.items():
#     mun = pd.DataFrame(P["municipios_por_ccaa"][ccaa])
#     w = mun["poblacion"].to_numpy(dtype=float)
#     elegidos = mun.iloc[rng.choice(len(mun), size=len(filas), p=w / w.sum())]
#     df.loc[filas, "provincia"] = elegidos["provincia"].to_numpy()
#     df.loc[filas, "municipio"] = elegidos["municipio"].to_numpy()
#     df.loc[filas, "lat"] = elegidos["lat"].to_numpy()
#     df.loc[filas, "lon"] = elegidos["lon"].to_numpy()
# df["lat"] = (df["lat"] + rng.normal(0, 0.01, N)).round(5)    # ~1 km de dispersión
# df["lon"] = (df["lon"] + rng.normal(0, 0.01, N)).round(5)

# # --- empleados (enunciado: 250-300, algo más cerca de 250) --------------------
# emp = np.arange(P["empleados_min"], P["empleados_max"] + 1)
# pesos = np.linspace(1.5, 1.0, len(emp))
# df["num_empleados"] = rng.choice(emp, size=N, p=pesos / pesos.sum())

# # --- facturación (INE Estadística Estructural, tramo 250+) --------------------
# fact_emp = df["sector"].map(P["facturacion_por_empleado_eur"])
# variacion = rng.lognormal(0, P["facturacion_sigma_lognormal"], N)
# df["facturacion_eur"] = (df["num_empleados"] * fact_emp * variacion).round(-3).astype(int)

# # =============================================================================
# # BLOQUE B · Qué tecnología usa
# # =============================================================================

# # --- proveedor de correo (medición MX) ---------------------------------------
# df["proveedor_correo"] = sortear(P["p_proveedor_correo"], N)

# # --- usa Windows (StatCounter), coherente con el correo ----------------------
# # Con M365 casi seguro que sí (95 %). Para el resto, calculamos la probabilidad
# # necesaria para que el total salga igual que StatCounter.
# P_WIN_SI_M365 = 0.95
# p_m365 = P["p_proveedor_correo"]["M365"]
# p_win_resto = (P["p_usa_windows"] - p_m365 * P_WIN_SI_M365) / (1 - p_m365)
# p_win = np.where(df["proveedor_correo"] == "M365", P_WIN_SI_M365, p_win_resto)
# df["usa_windows"] = rng.random(N) < p_win

# # --- competidor en el correo (medición MX) -----------------------------------
# df["competidor_correo"] = sortear(P["p_competidor_correo"], N)

# # =============================================================================
# # BLOQUE C · Qué necesita
# # =============================================================================
# df["tiene_backup"] = rng.random(N) < P["p_tiene_backup"]
# df["formacion_ciber"] = rng.random(N) < P["p_formacion_ciber"]
# df["incidente_previo"] = rng.random(N) < P["p_incidente_previo"]
# df["sector_nis2"] = df["sector"].isin(P["sectores_nis2"])

# # =============================================================================
# # GUARDAR + comprobación
# # =============================================================================
# df.to_csv("empresas_sinteticas.csv", index=False, encoding="utf-8")

# print(f"empresas_sinteticas.csv · {len(df)} filas · {df.shape[1]} columnas · nulos: {df.isna().sum().sum()}")
# print(df.head(5).T.to_string())
# print("\nComprobación (generado vs parámetro):")
# print(f"  usa_windows      {df['usa_windows'].mean():.3f}  vs {P['p_usa_windows']}")
# print(f"  tiene_backup     {df['tiene_backup'].mean():.3f}  vs {P['p_tiene_backup']}")
# print(f"  formacion_ciber  {df['formacion_ciber'].mean():.3f}  vs {P['p_formacion_ciber']}")
# print(f"  incidente_previo {df['incidente_previo'].mean():.3f}  vs {P['p_incidente_previo']}")
# print("  proveedor_correo", df["proveedor_correo"].value_counts(normalize=True).round(3).to_dict())
# print("  competidor       ", df["competidor_correo"].value_counts(normalize=True).round(3).to_dict())