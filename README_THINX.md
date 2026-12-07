## Thinx Extension

The Thinx extension enhances the HDS Centralized Common Data Model to support the representation of individual actors involved in reported human trafficking incidents and other human rights abuses.

### Ontology additions

- `hds:Actor`: A subclass of `hds:Person` representing an individual reported to be involved in an incident.
- `hds:alias`: A datatype property supporting alternative names, nicknames and pseudonyms.
- Shared coercion characteristics using the existing `hds:IncidentCharacteristic` class.

Existing properties, including `foaf:name`, `dcterms:identifier`, `hds:actorType`, `hds:nationality` and `hds:involves`, are reused to support interoperability and avoid duplication.

### SHACL validation

The validation shapes are extended to support actor identification, calendar dates and additional coercion characteristics. Actor identification fields remain optional to accommodate incomplete information and privacy requirements.

### Synthetic example

The file `examples/thinx-incident.ttl` contains two synthetic incidents demonstrating individual actor identification, repeated actor references, geographical locations, incident dates and coercion characteristics.

### Competency queries

Three SPARQL competency queries are provided in `queries/thinx/`:

- Q1: Retrieve trafficking incidents with their dates and locations.
- Q2: Retrieve actors associated with reported incidents.
- Q3: Search for incidents using an actor's name, alias or identifier.

### Testing

The file `tests/test_thinx_model.py` contains nine automated tests covering ontology definitions, SHACL validation, actor identification and competency queries.

Run the tests using:

`python -m pytest tests/test_thinx_model.py -v`
