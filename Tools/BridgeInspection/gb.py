"""Tiny builder for BlueprintService.build_graph.

    g = G(bp_path, "MyFunc")                  # function graph (entry / result found automatically)
    a = g.call("KismetMathLibrary", "Add_IntInt", A=g.get("Count").o("Count"), B=1)
    s = g.set("Count", a.o())                 # variable set; value = pin source or literal
    g.chain(g.entry, s)                       # exec: then -> execute
    loop = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    g.run()                                   # build_graph + returns result

Pin sources are Src objects (node.o("Pin")); anything else is written as a pin default.
Macros / existing nodes are referenced by GUID, new nodes by local ref.
"""
import unreal

BS = unreal.BlueprintService


class Src:
    def __init__(self, node, pin):
        self.node, self.pin = node, pin

    def s(self):
        return "%s.%s" % (self.node.ref, self.pin)


class N:
    def __init__(self, g, ref, default_out=None):
        self.g, self.ref, self.dout = g, ref, default_out

    def o(self, pin=None):
        return Src(self, pin or self.dout or "ReturnValue")

    def __getitem__(self, pin):
        return Src(self, pin)


class G:
    def __init__(self, bp, graph, self_class=None):
        self.bp, self.graph = bp, graph
        self.self_class = self_class or bp.rsplit("/", 1)[1] + "_C"
        self.nodes, self.conns, self.pins = [], [], []
        self.k = 0
        self.entry = self.result = None
        for n in BS.get_nodes_in_graph(bp, graph) or []:
            if n.node_type == "K2Node_FunctionEntry":
                self.entry = N(self, n.node_id, "then")
            elif n.node_type == "K2Node_FunctionResult":
                self.result = N(self, n.node_id)
            elif n.node_type in ("K2Node_Event", "K2Node_CustomEvent"):
                setattr(self, "ev_" + n.node_title.split("\r")[0].replace(" ", ""), N(self, n.node_id, "then"))

    # ---------------------------------------------------------------- nodes
    def _add(self, typ, params, pins, out=None):
        self.k += 1
        ref = "%s_%d" % (typ, self.k)
        self.nodes.append({"ref": ref, "type": typ, "params": params})
        n = N(self, ref, out)
        self.wire(n, pins)
        return n

    def wire(self, n, pins):
        for p, v in pins.items():
            p = "self" if p == "self_" else p.replace("__", " ")
            if isinstance(v, Src):
                self.conns.append({"from_": v.s(), "to": "%s.%s" % (n.ref, p)})
            elif isinstance(v, N):
                self.conns.append({"from_": v.o().s(), "to": "%s.%s" % (n.ref, p)})
            elif v is not None:
                if isinstance(v, bool):
                    v = "true" if v else "false"
                self.pins.append({"node_ref": n.ref, "pin_name": p, "value": str(v)})
        return n

    def call(self, cls, fn, out=None, **pins):
        return self._add("function_call", {"class": cls, "function": fn}, pins, out)

    def me(self, fn, out=None, **pins):
        return self.call(self.self_class, fn, out, **pins)

    def get(self, var):
        return self._add("variable_get", {"variable": var}, {}, var)

    def set(self, var, value=None):
        return self._add("variable_set", {"variable": var}, {var: value} if value is not None else {}, "then")

    def mget(self, cls, member, obj):
        return self._add("member_get", {"member": member, "class": cls}, {"self_": obj}, member)

    def mset(self, cls, member, obj, value):
        return self._add("member_set", {"member": member, "class": cls}, {"self_": obj, member: value}, "then")

    def branch(self, cond):
        return self._add("branch", {}, {"Condition": cond}, "then")

    def cast(self, cls, obj):
        return self._add("cast", {"target_class": cls}, {"Object": obj}, "then")

    def key(self, key, out=None, **pins):
        return self._add("spawner_key", {"key": key}, pins, out)

    def macro(self, name, **pins):
        nid = BS.add_macro_instance_node(self.bp, self.graph, name, 0, 0)
        if not nid:
            raise RuntimeError("macro %s failed" % name)
        n = N(self, nid, "LoopBody")
        self.wire(n, pins)
        return n

    # ---------------------------------------------------------------- helpers
    def chain(self, *items):
        """exec chain: N -> uses 'then'; Src -> that named exec out. Target is always 'execute'."""
        for a, b in zip(items, items[1:]):
            src = a if isinstance(a, Src) else Src(a, "then")
            tgt = b.node if isinstance(b, Src) else b
            self.conns.append({"from_": src.s(), "to": "%s.execute" % tgt.ref})
        return items[-1]

    def ex(self, src, dst):
        """explicit exec connection: src Src (or N -> 'then'), dst N"""
        if isinstance(src, N):
            src = Src(src, "then")
        self.conns.append({"from_": src.s(), "to": "%s.execute" % dst.ref})

    def ret(self, **pins):
        self.wire(self.result, pins)
        return self.result

    # common math shortcuts
    def m(self, fn, **pins):
        return self.call("KismetMathLibrary", fn, **pins)

    def arr(self, fn, **pins):
        return self.call("KismetArrayLibrary", fn, **pins)

    def aget(self, array_src, index):
        return self.call("KismetArrayLibrary", "Array_Get", out="Item", TargetArray=array_src, Index=index)

    def aset(self, array_src, index, item):
        return self.call("KismetArrayLibrary", "Array_Set", out="then", TargetArray=array_src, Index=index, Item=item,
                         bSizeToFit=False)

    def run(self, compile_after=False, layout=True):
        res = BS.build_graph(self.bp, self.graph, self.nodes, self.conns, self.pins, layout, compile_after)
        return res


def report(res):
    out = {"ok": getattr(res, "success", None)}
    for k in ("errors", "warnings"):
        v = list(getattr(res, k, []) or [])
        if v:
            out[k] = v[:15]
    return out
