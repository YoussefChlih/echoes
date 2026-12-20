import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from echoes_cli.app import main
raise SystemExit(main())
