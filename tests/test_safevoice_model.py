"""SafeVoice proposal: the synthetic example conforms, deliberate mistakes are rejected, and the six
competency queries (examples of what the model must answer) return data from the example."""
import unittest
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

ROOT = Path(__file__).resolve().parents[1]
HDS = Namespace("https://vodan-development.github.io/HDS-Centralized-Common-Data-Model/hds-cdm.ttl#")
EX = Namespace("https://example.org/safevoice/")
EXAMPLE = ROOT / "examples" / "safevoice-incident.ttl"


def _graph():
    return Graph().parse(EXAMPLE, format="turtle")


def _with_ontology(instance):
    return instance + Graph().parse(ROOT / "hds-cdm.ttl", format="turtle")


def _conforms(instance):
    """Same way as validate.py: the instance data is added to the ontology and checked against the shapes."""
    data = Graph().parse(ROOT / "hds-cdm.ttl", format="turtle")
    data += instance
    shapes = Graph().parse(ROOT / "hds-cdm-shapes.ttl", format="turtle")
    return validate(data, shacl_graph=shapes)[0]


class SafeVoiceModel(unittest.TestCase):
    def test_example_conforms(self):
        self.assertTrue(_conforms(_graph()))

    def test_deliberate_mistakes_are_rejected(self):
        g0 = _graph()
        incident = next(g0.subjects(RDF.type, HDS.Incident))
        record = next(g0.subjects(RDF.type, HDS.Record))
        source = next(g0.objects(incident, HDS.informationSource))
        place = next(g0.objects(incident, HDS.hasLocation))
        perpetrator = next(g0.subjects(HDS.perpetratorCategory, None))
        mistakes = {
            "unknown information source": (source, HDS.sourceType, Literal("Carrier pigeon")),
            "reported time of a wrong type": (incident, HDS.reportedAt, Literal("yesterday")),
            "record number zero": (record, HDS.recordNumber, Literal(0, datatype=XSD.integer)),
            "location without a valid type": (place, HDS.locationType, HDS.Incident),
            "unknown location precision": (place, HDS.locationPrecision, Literal("Somewhere")),
            "unknown basis of knowledge": (next(g0.subjects(RDF.type, HDS.Person)), HDS.basisOfKnowledge, Literal("Rumour")),
            "sensitivity outside the scheme": (next(g0.subjects(RDF.type, HDS.Person)), HDS.sensitivity, HDS.birthPlace),
            "latitude out of range": (place, URIRef("http://schema.org/latitude"), Literal(95.0, datatype=XSD.float)),
            "perpetrator outside a perpetrator group": (perpetrator, URIRef("http://purl.org/dc/terms/isPartOf"), record),
        }
        for name, triple in mistakes.items():
            with self.subTest(name):
                g = _graph()
                g.set(triple)
                self.assertFalse(_conforms(g), name)

    def test_competency_queries_return_data(self):
        g = _with_ontology(_graph())
        queries = sorted((ROOT / "queries" / "safevoice").glob("q*.rq"))
        self.assertEqual(len(queries), 6)
        for q in queries:
            with self.subTest(q.name):
                self.assertGreater(len(list(g.query(q.read_text(encoding="utf-8")))), 0, q.name)

    def test_nationalities_and_records(self):
        g = _graph()
        nat = {str(r.nationality): int(r.incidents) for r in g.query((ROOT / "queries/safevoice/q3_victim_nationalities.rq").read_text())}
        self.assertEqual(nat, {"Eritrea": 1, "Sudan": 2})
        records = list(g.query((ROOT / "queries/safevoice/q1_records_and_versions.rq").read_text()))
        self.assertEqual([int(r.recordNumber) for r in records], [1, 2])

    def test_a_date_only_report_is_allowed(self):
        g = _graph()
        values = {l.datatype for l in g.objects(None, HDS.reportedAt)}
        self.assertEqual(values, {XSD.dateTime, XSD.date})


if __name__ == "__main__":
    unittest.main()
