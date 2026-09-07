from pathlib import Path

import fastf1
import matplotlib.pyplot as plt
import pandas as pd
from fastf1 import plotting


SESSION_OPTIONS = "FP1, FP2, FP3, Q, R, SQ ou S"

ANALYSIS_OPTIONS = {
    "1": "Velocidade ao longo do circuito",
    "2": "Acelerador",
    "3": "Freio",
    "4": "Marcha",
    "5": "RPM",
    "6": "DRS",
    "7": "Traçado GPS",
    "8": "Aceleração estimada",
    "9": "Tempos de volta",
    "10": "Tempos dos setores",
    "11": "Pneus e stints",
    "12": "Paradas nos boxes",
    "13": "Clima",
    "14": "Posições durante a sessão",
}

TELEMETRY_OPTIONS = {
    "1": ("Speed", "Velocidade (km/h)"),
    "2": ("Throttle", "Acelerador (%)"),
    "3": ("Brake", "Freio"),
    "4": ("nGear", "Marcha"),
    "5": ("RPM", "RPM"),
    "6": ("DRS", "DRS"),
}


def configure_fastf1():
    """Ativa o cache na pasta do próprio projeto e o estilo do FastF1."""
    cache_dir = Path(__file__).resolve().parent / "f1_cache"
    cache_dir.mkdir(exist_ok=True)
    fastf1.Cache.enable_cache(str(cache_dir))
    plotting.setup_mpl()


def ask_session():
    """Lê os dados básicos da sessão com mensagens consistentes."""
    while True:
        try:
            year = int(input("Ano do GP: ").strip())
            break
        except ValueError:
            print("Digite um ano válido, por exemplo, 2024.")

    grand_prix = input("GP ou circuito (em inglês): ").strip()
    session_name = input(f"Sessão ({SESSION_OPTIONS}): ").strip().upper()
    return year, grand_prix, session_name


def choose_analysis():
    print("\nDADOS DISPONÍVEIS")
    print("-" * 20)
    for number, description in ANALYSIS_OPTIONS.items():
        print(f"{number:>2}. {description}")

    while True:
        choice = input("\nEscolha o número do dado: ").strip()
        if choice in ANALYSIS_OPTIONS:
            return choice
        print("Opção inválida. Escolha um número da lista.")


def choose_drivers(session):
    """Permite comparar todos os pilotos ou apenas alguns deles."""
    drivers = list(session.drivers)
    print("\nPILOTOS DISPONÍVEIS")
    print(", ".join(drivers))
    selected = input(
        "Pilotos separados por vírgula (Enter para todos): "
    ).strip()

    if not selected:
        return drivers

    selected_drivers = [driver.strip().upper() for driver in selected.split(",")]
    valid_drivers = [driver for driver in selected_drivers if driver in drivers]
    invalid_drivers = [driver for driver in selected_drivers if driver not in drivers]
    if invalid_drivers:
        print(f"Pilotos ignorados: {', '.join(invalid_drivers)}")
    if valid_drivers:
        return valid_drivers

    print("Nenhum piloto válido foi informado. Usando todos os pilotos.")
    return drivers


def fastest_telemetry(session, driver):
    """Retorna a telemetria da volta mais rápida de um piloto."""
    laps = session.laps.pick_driver(driver)
    if laps.empty:
        return None, None

    fastest_lap = laps.pick_fastest()
    if fastest_lap.empty:
        return None, None
    return fastest_lap, fastest_lap.get_telemetry().add_distance()


def team_color(lap, session):
    """Obtém a cor oficial, com fallback para sessões incompletas."""
    try:
        return fastf1.plotting.get_team_color(lap["Team"], session=session)
    except (KeyError, TypeError, ValueError):
        return None


def plot_telemetry(session, drivers, metric):
    """Compara uma grandeza da telemetria na volta mais rápida."""
    column, label = TELEMETRY_OPTIONS[metric]
    figure, axis = plt.subplots(figsize=(12, 6))
    plotted = 0

    for driver in drivers:
        try:
            lap, telemetry = fastest_telemetry(session, driver)
            if telemetry is None or column not in telemetry:
                print(f"Sem dado de {label.lower()} para {driver}.")
                continue

            color = team_color(lap, session)
            axis.plot(
                telemetry["Distance"],
                telemetry[column],
                label=driver,
                color=color,
                alpha=0.85,
            )
            plotted += 1
        except Exception as error:
            print(f"Não foi possível processar {driver}: {error}")

    if not plotted:
        print("Nenhum dado de telemetria pôde ser exibido.")
        return
    format_plot(axis, session, label, "Distância (m)")
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.show()


def plot_gps(session, drivers):
    """Desenha o traçado X/Y da volta mais rápida de cada piloto."""
    figure, axis = plt.subplots(figsize=(10, 8))
    plotted = 0

    for driver in drivers:
        try:
            lap, telemetry = fastest_telemetry(session, driver)
            if telemetry is None or not {"X", "Y"}.issubset(telemetry.columns):
                continue
            axis.plot(
                telemetry["X"],
                telemetry["Y"],
                label=driver,
                color=team_color(lap, session),
            )
            plotted += 1
        except Exception as error:
            print(f"Não foi possível processar o GPS de {driver}: {error}")

    if not plotted:
        print("Nenhum traçado GPS pôde ser exibido.")
        return
    axis.set_title("Traçado GPS na volta mais rápida")
    axis.set_xlabel("Coordenada X")
    axis.set_ylabel("Coordenada Y")
    axis.axis("equal")
    axis.grid(True, linestyle="--", alpha=0.4)
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    figure.tight_layout()
    plt.show()


def plot_acceleration(session, drivers):
    """Estima a aceleração longitudinal a partir da velocidade e do tempo."""
    figure, axis = plt.subplots(figsize=(12, 6))
    plotted = 0

    for driver in drivers:
        try:
            lap, telemetry = fastest_telemetry(session, driver)
            if telemetry is None or not {"Speed", "Time"}.issubset(telemetry.columns):
                continue
            seconds = telemetry["Time"].dt.total_seconds()
            acceleration = (telemetry["Speed"] / 3.6).diff() / seconds.diff()
            acceleration = acceleration.replace([float("inf"), -float("inf")], pd.NA)
            axis.plot(
                telemetry["Distance"],
                acceleration,
                label=driver,
                color=team_color(lap, session),
            )
            plotted += 1
        except Exception as error:
            print(f"Não foi possível calcular a aceleração de {driver}: {error}")

    if not plotted:
        print("Não foi possível calcular a aceleração.")
        return
    format_plot(axis, session, "Aceleração estimada (m/s²)", "Distância (m)")
    axis.axhline(0, color="black", linewidth=0.8)
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.show()


def format_plot(axis, session, ylabel, xlabel):
    event_name = session.event.get("EventName", "GP")
    axis.set_title(f"{ylabel} por distância\n{event_name}")
    axis.set_xlabel(xlabel)
    axis.set_ylabel(ylabel)
    axis.grid(True, linestyle="--", alpha=0.4)
    axis.figure.tight_layout()


def print_lap_times(session, drivers):
    columns = ["Driver", "LapNumber", "LapTime", "Compound", "TyreLife"]
    data = session.laps.pick_drivers(drivers)[columns].dropna(subset=["LapTime"])
    if data.empty:
        print("Não há tempos de volta disponíveis.")
        return
    data = data.sort_values("LapTime").head(30).copy()
    data["LapTime"] = data["LapTime"].dt.total_seconds().round(3)
    print("\nMELHORES VOLTAS (segundos)\n")
    print(data.to_string(index=False))


def print_sector_times(session, drivers):
    columns = ["Driver", "LapNumber", "Sector1Time", "Sector2Time", "Sector3Time"]
    data = session.laps.pick_drivers(drivers)[columns].dropna(how="all")
    if data.empty:
        print("Não há tempos de setor disponíveis.")
        return
    for column in columns[2:]:
        data[column] = data[column].dt.total_seconds().round(3)
    data = data.sort_values(columns[2:]).groupby("Driver", as_index=False).first()
    print("\nMELHORES SETORES DE CADA PILOTO (segundos)\n")
    print(data.to_string(index=False))


def print_stints(session, drivers):
    columns = ["Driver", "Stint", "Compound", "TyreLife", "LapNumber"]
    data = session.laps.pick_drivers(drivers)[columns].dropna(subset=["Stint"])
    if data.empty:
        print("Não há dados de pneus disponíveis.")
        return
    summary = data.groupby(columns[:3], dropna=False).agg(
        Volta_inicial=("LapNumber", "min"),
        Volta_final=("LapNumber", "max"),
        Voltas=("LapNumber", "count"),
        Vida_final_do_pneu=("TyreLife", "max"),
    ).reset_index()
    print("\nPNEUS E STINTS\n")
    print(summary.to_string(index=False))


def print_pit_stops(session, drivers):
    columns = ["Driver", "LapNumber", "PitInTime", "PitOutTime"]
    data = session.laps.pick_drivers(drivers)[columns]
    data = data[data[["PitInTime", "PitOutTime"]].notna().any(axis=1)]
    if data.empty:
        print("Nenhuma parada nos boxes foi registrada nesta sessão.")
        return
    print("\nPARADAS NOS BOXES\n")
    print(data.to_string(index=False))


def print_weather(session):
    weather = session.weather_data
    if weather is None or weather.empty:
        print("Não há dados meteorológicos para esta sessão.")
        return
    columns = [
        column for column in [
            "Time", "AirTemp", "Humidity", "Pressure", "Rainfall",
            "TrackTemp", "WindDirection", "WindSpeed",
        ] if column in weather.columns
    ]
    print("\nCLIMA DA SESSÃO\n")
    print(weather[columns].describe().round(2).to_string())


def plot_positions(session, drivers):
    figure, axis = plt.subplots(figsize=(12, 6))
    plotted = 0
    for driver in drivers:
        data = session.laps.pick_driver(driver)
        if "Position" not in data or data["Position"].dropna().empty:
            continue
        axis.plot(data["LapNumber"], data["Position"], marker=".", label=driver)
        plotted += 1
    if not plotted:
        print("Não há posições registradas nesta sessão.")
        return
    axis.set_title("Evolução das posições")
    axis.set_xlabel("Número da volta")
    axis.set_ylabel("Posição")
    axis.invert_yaxis()
    axis.grid(True, linestyle="--", alpha=0.4)
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    figure.tight_layout()
    plt.show()


def analyze(session, drivers, choice):
    """Executa a análise selecionada pelo usuário."""
    if choice in TELEMETRY_OPTIONS:
        plot_telemetry(session, drivers, choice)
    elif choice == "7":
        plot_gps(session, drivers)
    elif choice == "8":
        plot_acceleration(session, drivers)
    elif choice == "9":
        print_lap_times(session, drivers)
    elif choice == "10":
        print_sector_times(session, drivers)
    elif choice == "11":
        print_stints(session, drivers)
    elif choice == "12":
        print_pit_stops(session, drivers)
    elif choice == "13":
        print_weather(session)
    elif choice == "14":
        plot_positions(session, drivers)


def main():
    configure_fastf1()
    print("ANALISADOR DE SESSÕES DE FÓRMULA 1")
    print("=" * 38)
    year, grand_prix, session_name = ask_session()

    try:
        print("\nCarregando a sessão. Isso pode levar algum tempo na primeira execução...")
        session = fastf1.get_session(year, grand_prix, session_name)
        session.load()
    except Exception as error:
        print(f"Não foi possível carregar a sessão: {error}")
        return

    drivers = choose_drivers(session)
    choice = choose_analysis()
    print("\nProcessando dados...\n")
    analyze(session, drivers, choice)
    print("\nAnálise concluída.")


if __name__ == "__main__":
    main()
