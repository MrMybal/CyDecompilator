"""Resolve the live instruction to an exact analysis address and available C markup."""
from pathlib import Path

from cydec.mcp import CyToolError

from . import process
from .engines import get
from .engines.ghidra import SCRIPTS
from .engines.native import Walker, disassembler
from .paths import read_json


def _ghidra(session, address, watch, context):
    project = session.project
    engine = get('ghidra')
    engine.require()
    output = Path(context.workdir) / 'native-debug-location.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.unlink(missing_ok=True)
    gproj = project.engine_dir('ghidra') / 'gproj'
    command = [engine._headless(), str(gproj), 'cydec', '-process', project.binary.name,
               '-noanalysis', '-readOnly', '-scriptPath', str(SCRIPTS), '-postScript', 'CyDebugLocate.java',
               str(output), address, watch.get('staticAddress', 'none') if watch else 'none',
               watch.get('access', 'write') if watch else 'write']
    code, out, err = process.run(command, context=context, env=engine._environment(),
                                 timeout=90, log_name='native-debug-location')
    result = read_json(output)
    if code or 'imageBase' not in result:
        raise CyToolError('EngineFailed', 'Cannot link the pause to Ghidra. ' + process.tail(err or out, 8))
    if int(result['imageBase'], 16) != session.static_base:
        raise CyToolError('Conflict', 'The Ghidra image base changed. Start a new native debug session.')
    address = result.get('functionAddress')
    if address and int(address, 16) in session.functions:
        function = session.functions[int(address, 16)]
        result.update(functionId=function['id'], functionName=function['name'])
    return result


def _native(session, address, context):
    project = session.project
    engine = get(session.engine)
    image = engine._image(project)
    pc = int(address, 16)
    decoder = disassembler(image)
    walker = Walker(image, decoder)
    candidates = [(start, row) for start, row in session.functions.items()
                  if start == pc or start <= pc < start + row.get('size', 0)]
    entry = session.functions.get(pc)
    if entry:
        candidates = [(pc, entry)]
    matches = []
    if len(candidates) <= 16:
        for start, row in candidates:
            context.check()
            instructions, _, _, _ = walker.walk(start, session.functions)
            instruction = next((item for item in instructions if item.address == pc), None)
            if instruction:
                matches.append((row, instruction))
    if len(matches) != 1:
        return {}
    row, instruction = matches[0]
    result = {'functionId': row['id'], 'functionName': row['name'],
              'instruction': {'address': address, 'text': f'{instruction.mnemonic} {instruction.op_str}'.rstrip()}}
    if session.engine == 'cdec':
        from .service import decompile
        code = decompile(project.id, row['id'], session.engine, context).get('code', '')
        result.update(code=code[:100000], codeLimited=len(code) > 100000)
    return result


def resolve(session, record, watch, context):
    with session.project.lock:
        if session.engine == 'ghidra':
            return _ghidra(session, record['staticAddress'], watch, context)
        return _native(session, record['staticAddress'], context)
