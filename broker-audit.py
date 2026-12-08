import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "broker"))
from zerotrust_broker.cli import main
raise SystemExit(main())
