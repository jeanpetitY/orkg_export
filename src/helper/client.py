from dotenv import load_dotenv
import requests

from src.core.config import Settings

load_dotenv()


class ORKGClient:
    def __init__(self):
        self.settings = Settings.from_env()
        self.sparql_client = SPARQLClient()

    def get_paper(self, paper_id: str) -> dict:
        response = requests.get(
            f"{self.settings.orkg_api_endpoint}/papers/{paper_id}",
            headers={"Accept": "application/vnd.orkg.paper.v2+json"},
            timeout=20,
        )
        if response.status_code == 404:
            raise LookupError(f'Paper "{paper_id}" was not found.')
        if response.status_code != 200:
            raise RuntimeError(
                f"ORKG paper request failed with status code {response.status_code}: {response.text}"
            )

        return response.json()

    def get_paper_contributions(self, paper_id: str) -> dict:
        paper = self.get_paper(paper_id)
        return {
            "paper_id": paper["id"],
            "paper_title": paper["title"],
            "contributions": paper.get("contributions", []),
        }

    def get_contribution_properties(self, contribution_id: str) -> dict:
        results = self.sparql_client.query(_contribution_properties_query(contribution_id))
        contribution = {}

        for binding in results["results"]["bindings"]:
            property_label = _binding_text(binding, "propertyLabel") or _uri_name(
                binding["property"]["value"]
            )
            value = _binding_text(binding, "valueLabel") or _binding_text(binding, "value")

            if property_label in contribution:
                current_value = contribution[property_label]
                if isinstance(current_value, list):
                    current_value.append(value)
                else:
                    contribution[property_label] = [current_value, value]
            else:
                contribution[property_label] = value

        return contribution

    def export_paper_contributions(self, paper_id: str) -> list[dict]:
        paper = self.get_paper(paper_id)
        contributions = []
        for contribution in paper.get("contributions", []):
            properties = self.get_contribution_properties(contribution["id"])
            if properties:
                properties = {"contribution_id": contribution["id"], **properties}
                contributions.append(properties)

        return [
            {
                "paper_title": paper["title"],
                "paper_id": paper["id"],
                "contributions": contributions,
            }
        ]


class SPARQLClient:
    def __init__(self):
        self.settings = Settings.from_env()

    def query(self, sparql_query: str):
        return self.query_endpoint(self.settings.orkg_sparql_endpoint, sparql_query)

    def query_post(self, sparql_query: str):
        response = requests.post(
            self.settings.orkg_sparql_endpoint,
            data={"query": sparql_query},
            headers=self.settings.header,
        )
        if response.status_code != 200:
            raise Exception(
                f"SPARQL query failed with status code {response.status_code}: {response.text}"
            )

        return response.json()

    def query_endpoint(self, endpoint: str, sparql_query: str):
        response = requests.get(
            endpoint,
            params={"query": sparql_query},
            headers=self.settings.header,
        )
        if response.status_code != 200:
            raise Exception(
                f"SPARQL query failed with status code {response.status_code}: {response.text}"
            )

        return response.json()

    def query_raw(self, sparql_query: str, accept: str) -> str:
        headers = {**self.settings.header, "Accept": accept}
        response = requests.post(
            self.settings.orkg_sparql_endpoint,
            data={"query": sparql_query},
            headers=headers,
        )
        if response.status_code != 200:
            raise Exception(
                f"SPARQL query failed with status code {response.status_code}: {response.text}"
            )

        return response.text


def _contribution_properties_query(contribution_id: str) -> str:
    return f"""
PREFIX orkg: <http://orkg.org/orkg/resource/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?property ?propertyLabel ?value ?valueLabel WHERE {{
  orkg:{contribution_id} ?property ?value .
  FILTER(?property != rdf:type && ?property != rdfs:label)
  OPTIONAL {{ ?property rdfs:label ?propertyLabel . }}
  OPTIONAL {{ ?value rdfs:label ?valueLabel . }}
}}
ORDER BY ?propertyLabel ?valueLabel ?value
"""


def _binding_text(binding: dict, key: str) -> str | None:
    if key not in binding:
        return None
    return binding[key]["value"]


def _uri_name(uri: str) -> str:
    return uri.rstrip("/").rsplit("/", maxsplit=1)[-1]
