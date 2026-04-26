import asyncio
from nexus_prime.core.orchestrator import Orchestrator

async def main():
    orc = Orchestrator()
    res = await orc.run("test", status_callback=lambda p, s: print(p, s.current_step_index))
    print(res)

asyncio.run(main())
