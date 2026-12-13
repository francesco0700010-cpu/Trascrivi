import sys
import lezioni
if __name__ == '__main__':
    if sys.argv[1:] == ['debug-mlx']:
        import traceback
        try:
            import mlx.core
            from mlx_audio.stt import load
            print('MLX import OK')
        except Exception:
            traceback.print_exc()
            raise SystemExit(1)
        raise SystemExit(0)
    args = sys.argv[1:] or ['interfaccia']
    raise SystemExit(lezioni.main(args))
