"""Launcher do Gerador RSM: roda o app Streamlit como programa de Windows, sem janela de terminal.

- Abre o navegador sozinho quando o servidor fica pronto.
- Encerra sozinho quando a última aba do navegador é fechada (ou pelo botão "Encerrar programa").
- Só permite uma cópia aberta: um segundo duplo clique apenas reabre o navegador.
- Sem terminal, as mensagens vão para %LOCALAPPDATA%\\GeradorRSM\\rsm.log.
"""
import multiprocessing
import os
import socket
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

NOME = "GeradorRSM"
GRACA_SEM_ABAS = 60         # segundos sem nenhuma aba aberta antes de encerrar (cobre recarregar a página)
ESPERA_PRIMEIRA_ABA = 180   # se nenhum navegador conectar nesse tempo, encerra
_MUTEX = None               # mantém o "mutex" do Windows vivo enquanto o programa roda


def pasta_dados() -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    pasta = Path(base) / NOME
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def pasta_base() -> str:
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def avisar(titulo: str, mensagem: str, erro: bool = True) -> None:
    """Mostra uma caixa de mensagem (o programa não tem terminal para escrever)."""
    try:
        if os.name == "nt":
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, mensagem, titulo, 0x10 if erro else 0x40)
            return
    except Exception:
        pass
    print(f"{titulo}: {mensagem}", file=sys.stderr)


def ja_esta_rodando() -> bool:
    """Windows: True se outra cópia do programa já está aberta."""
    global _MUTEX
    if os.name != "nt":
        return False
    import ctypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.restype = ctypes.c_void_p
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    _MUTEX = k32.CreateMutexW(None, False, "Local\\GeradorRSM_instancia_unica")
    return ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS


def redirecionar_saida():
    """Sem terminal, sys.stdout/sys.stderr são None e o Streamlit quebraria: manda tudo para um log."""
    if sys.stdout is not None and sys.stderr is not None:
        return None
    log = open(pasta_dados() / "rsm.log", "w", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = log
    return log


def porta_livre(preferida: int = 8501) -> int:
    for porta in range(preferida, preferida + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", porta)) != 0:
                return porta
    raise RuntimeError("Nenhuma porta livre encontrada.")


def servidor_no_ar(porta: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", porta)) == 0


def abrir_quando_pronto(porta_ou_funcao, limite: float = 90) -> bool:
    """Espera o servidor responder e só então abre o navegador."""
    fim = time.time() + limite
    while time.time() < fim:
        try:
            porta = porta_ou_funcao() if callable(porta_ou_funcao) else porta_ou_funcao
        except Exception:
            porta = None
        if porta and servidor_no_ar(porta):
            webbrowser.open(f"http://127.0.0.1:{porta}")
            return True
        time.sleep(0.5)
    return False


def porta_da_outra_copia() -> int:
    return int((pasta_dados() / "porta.txt").read_text().strip())


def encerrar() -> None:
    try:
        sys.stdout.flush()
    except Exception:
        pass
    os._exit(0)


def contar_abas() -> int:
    from streamlit.runtime.runtime import Runtime
    return Runtime.instance()._session_mgr.num_active_sessions()


def vigiar_sessoes(contar, parar, graca=GRACA_SEM_ABAS, espera_inicial=ESPERA_PRIMEIRA_ABA, intervalo=2.0) -> None:
    """Chama parar() quando a última aba é fechada (depois de 'graca' segundos) ou se nenhuma abrir."""
    inicio = time.time()
    viu_aba = False
    vazio_desde = None
    while True:
        time.sleep(intervalo)
        agora = time.time()
        try:
            n = contar()
        except RuntimeError:        # servidor ainda subindo
            n = None
        except Exception:           # API interna do Streamlit mudou: o botão "Encerrar programa" continua valendo
            print("Vigia de abas desativada:\n" + traceback.format_exc())
            return
        if n is None:
            if agora - inicio >= espera_inicial:
                parar()
                return
            continue
        if n > 0:
            viu_aba, vazio_desde = True, None
        elif viu_aba:
            vazio_desde = vazio_desde or agora
            if agora - vazio_desde >= graca:
                parar()
                return
        elif agora - inicio >= espera_inicial:
            parar()
            return


def _importar_dependencias() -> None:
    # O PyInstaller só empacota o que é importado aqui (o app_rsm.py entra como arquivo de dados).
    import numpy  # noqa: F401
    import pandas  # noqa: F401
    import openpyxl  # noqa: F401
    import matplotlib
    matplotlib.use("Agg")  # gráficos são desenhados fora da thread principal
    import matplotlib.pyplot  # noqa: F401
    import mpl_toolkits.mplot3d  # noqa: F401


def principal() -> None:
    multiprocessing.freeze_support()

    if ja_esta_rodando():
        if not abrir_quando_pronto(porta_da_outra_copia, limite=60):
            avisar("Gerador RSM", "O programa já está aberto (ou ainda iniciando). Aguarde alguns segundos.", erro=False)
        return

    redirecionar_saida()
    _importar_dependencias()
    from streamlit.web import cli as stcli

    base = pasta_base()
    os.chdir(base)
    porta = porta_livre()
    (pasta_dados() / "porta.txt").write_text(str(porta))
    os.environ["RSM_EXE"] = "1"  # o app mostra o botão "Encerrar programa" só neste modo

    threading.Thread(target=abrir_quando_pronto, args=(porta,), daemon=True).start()
    threading.Thread(target=vigiar_sessoes, args=(contar_abas, encerrar), daemon=True).start()

    sys.argv = [
        "streamlit", "run", os.path.join(base, "app_rsm.py"),
        "--global.developmentMode=false",
        "--server.headless=true",
        "--server.address=127.0.0.1",   # só este computador: evita o aviso do firewall do Windows
        f"--server.port={porta}",
        "--server.fileWatcherType=none",
        "--browser.gatherUsageStats=false",
        "--client.toolbarMode=minimal",
        # Tema claro fixo (escala de cinza): não depende do tema escuro do Windows nem de arquivos.
        "--theme.base=light",
        "--theme.primaryColor=#262626",
        "--theme.backgroundColor=#FFFFFF",
        "--theme.secondaryBackgroundColor=#F2F2F2",
        "--theme.textColor=#111111",
    ]
    sys.exit(stcli.main())


if __name__ == "__main__":
    try:
        principal()
    except SystemExit:
        raise
    except Exception:
        detalhes = traceback.format_exc()
        try:
            (pasta_dados() / "erro.txt").write_text(detalhes, encoding="utf-8")
        except Exception:
            pass
        avisar("Gerador RSM", "Não foi possível iniciar o programa.\n\nDetalhes salvos em:\n" + str(pasta_dados()))
        sys.exit(1)
