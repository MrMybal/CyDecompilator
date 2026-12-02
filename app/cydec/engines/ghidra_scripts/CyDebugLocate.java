// Read-only address, instruction and pseudo-C linkage for a native debugger pause.
import com.google.gson.Gson;
import ghidra.app.decompiler.ClangToken;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.component.DecompilerUtils;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Instruction;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Collectors;

public class CyDebugLocate extends GhidraScript {
    private static String hex(Address address) {
        return "0x" + Long.toUnsignedString(address.getOffset(), 16);
    }

    private boolean matchesPc(ClangToken token, Address pc) {
        var op = token.getPcodeOp();
        return pc.equals(token.getMinAddress()) || (op != null && pc.equals(op.getSeqnum().getTarget()));
    }

    private boolean usesStorage(ClangToken token, Address storage) {
        var value = token.getVarnode();
        var variable = token.getHighVariable();
        var representative = variable != null ? variable.getRepresentative() : null;
        return (value != null && storage.equals(value.getAddress()))
            || (representative != null && storage.equals(representative.getAddress()));
    }

    private Map<String, Object> row(Instruction instruction) {
        return Map.of("address", hex(instruction.getAddress()), "text", instruction.toString());
    }

    @Override protected void run() throws Exception {
        String[] args = getScriptArgs();
        Address pc = toAddr(args[1]);
        Address storage = args[2].equals("none") ? null : toAddr(args[2]);
        var listing = currentProgram.getListing();
        var function = getFunctionContaining(pc);
        Map<String, Object> report = new LinkedHashMap<>();
        report.put("imageBase", hex(currentProgram.getImageBase()));
        Instruction atPc = listing.getInstructionAt(pc);
        if (atPc != null) {
            report.put("instruction", row(atPc));
        }
        if (storage != null) {
            var data = listing.getDefinedDataContaining(storage);
            if (data != null) {
                report.put("staticType", Map.of("name", data.getDataType().getDisplayName(),
                    "address", hex(data.getAddress()), "size", data.getLength()));
            }
            Instruction previous = listing.getInstructionBefore(pc);
            if (previous != null && pc.equals(previous.getMaxAddress().next()) && function != null
                && function.getBody().contains(previous.getAddress())
                && Arrays.stream(previous.getReferencesFrom()).anyMatch(ref ->
                    storage.equals(ref.getToAddress()) && (ref.getReferenceType().isWrite()
                        || (!args[3].equals("write") && ref.getReferenceType().isRead())))) {
                report.put("accessCandidate", row(previous));
            }
        }
        if (function != null) {
            report.put("functionAddress", hex(function.getEntryPoint()));
            report.put("functionName", function.getName(true));
            report.put("prototype", function.getPrototypeString(false, false));
            var decompiler = new DecompInterface();
            try {
                if (decompiler.openProgram(currentProgram)) {
                    var result = decompiler.decompileFunction(function, 20, monitor);
                    if (result.decompileCompleted()) {
                        var lines = DecompilerUtils.toLines(result.getCCodeMarkup());
                        var code = new StringBuilder();
                        var exact = new ArrayList<Integer>();
                        var references = new ArrayList<Integer>();
                        int count = 0;
                        for (var line : lines) {
                            monitor.checkCancelled();
                            if (count >= 1600 || code.length() >= 100000) {
                                break;
                            }
                            var tokens = line.getAllTokens();
                            code.append(line.getIndentString())
                                .append(tokens.stream().map(ClangToken::getText).collect(Collectors.joining()))
                                .append('\n');
                            count++;
                            if (tokens.stream().anyMatch(token -> matchesPc(token, pc))) {
                                exact.add(count);
                            }
                            if (storage != null && tokens.stream().anyMatch(token -> usesStorage(token, storage))) {
                                references.add(count);
                            }
                        }
                        report.put("code", code.toString());
                        report.put("instructionLines", exact);
                        report.put("memoryReferenceLines", references);
                        report.put("codeLimited", count < lines.size());
                    }
                }
            }
            finally {
                decompiler.dispose();
            }
        }
        Files.writeString(Path.of(args[0]), new Gson().toJson(report));
    }
}
