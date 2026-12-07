from pathlib import Path

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL, FOAF, DCTERMS
from pyshacl import validate


ROOT = Path(__file__).resolve().parents[1]

HDS = Namespace(
    "https://vodan-development.github.io/"
    "HDS-Centralized-Common-Data-Model/hds-cdm.ttl#"
)

EX = Namespace("https://example.org/thinx/")


def load_ontology():
    return Graph().parse(
        ROOT / "hds-cdm.ttl", format="turtle"
    )


def load_data():
    return Graph().parse(
        ROOT / "examples/thinx-incident.ttl",
        format="turtle"
    )


def load_graph():
    graph = load_ontology()
    graph += load_data()
    return graph


def run_query(filename):
    graph = load_graph()

    query = (
        ROOT / "queries" / "thinx" / filename
    ).read_text()

    return list(graph.query(query))


# --------------------------------------------------
# Ontology contract
# --------------------------------------------------

def test_actor_class():
    graph = load_ontology()

    assert (HDS.Actor, RDF.type, OWL.Class) in graph

    assert (
        HDS.Actor,
        RDFS.subClassOf,
        HDS.Person
    ) in graph


def test_alias_property():
    graph = load_ontology()

    assert (
        HDS.alias,
        RDF.type,
        OWL.DatatypeProperty
    ) in graph

    assert (
        HDS.alias,
        RDFS.domain,
        HDS.Person
    ) in graph


# --------------------------------------------------
# SHACL validation
# --------------------------------------------------

def test_thinx_example_conforms():
    conforms, _, report = validate(
        data_graph=load_graph(),
        shacl_graph=Graph().parse(
            ROOT / "hds-cdm-shapes.ttl",
            format="turtle"
        )
    )

    assert conforms, report


def test_invalid_alias_rejected():
    graph = load_graph()

    graph.add((
        EX.actor_001,
        HDS.alias,
        Literal(123)
    ))

    conforms, results, report = validate(
        data_graph=graph,
        shacl_graph=Graph().parse(
            ROOT / "hds-cdm-shapes.ttl",
            format="turtle"
        )
    )

    SH = Namespace("http://www.w3.org/ns/shacl#")

    assert not conforms, report

    assert any(
        (result, SH.focusNode, EX.actor_001) in results
        and (result, SH.resultPath, HDS.alias) in results
        and (
            result,
            SH.sourceConstraintComponent,
            SH.DatatypeConstraintComponent
        ) in results
        for result in results.subjects(
            RDF.type, SH.ValidationResult
        )
    )


# --------------------------------------------------
# Actor identification
# --------------------------------------------------

def test_actor_identification():
    graph = load_data()

    assert (
        EX.actor_001,
        FOAF.name,
        Literal("Synthetic Actor A")
    ) in graph

    assert (
        EX.actor_001,
        HDS.alias,
        Literal("Example Alias A")
    ) in graph

    assert (
        EX.actor_001,
        DCTERMS.identifier,
        Literal("THINX-TR-001")
    ) in graph


def test_actor_with_alias_only():
    graph = load_data()

    assert (
        EX.actor_002,
        HDS.alias,
        Literal("Example Alias B")
    ) in graph

    assert graph.value(EX.actor_002, FOAF.name) is None

    assert graph.value(
        EX.actor_002,
        DCTERMS.identifier
    ) is None


# --------------------------------------------------
# Competency queries
# --------------------------------------------------

def test_q1_incidents():
    results = run_query("q1_incidents.rq")

    assert len(results) == 2

    assert {row.incident for row in results} == {
        EX["incident_C-001"],
        EX["incident_C-002"]
    }


def test_q2_actors():
    results = run_query("q2_actors.rq")

    assert len(results) == 3

    assert {row.actor for row in results} == {
        EX.actor_001,
        EX.actor_002
    }


def test_q3_actor_identification():
    results = run_query(
        "q3_actor_identification.rq"
    )

    assert len(results) == 2

    assert all(
        row.actor == EX.actor_001
        for row in results
    )

    assert {row.incident for row in results} == {
        EX["incident_C-001"],
        EX["incident_C-002"]
    }