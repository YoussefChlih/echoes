import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from echoes_cli.server import main
raise SystemExit(main())
