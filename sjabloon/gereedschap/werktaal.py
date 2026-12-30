"""Zoekt onderzoekspraat in teksten die de familie leest.
Nieuwe woorden die er toch doorheen glipten: hier toevoegen, dan gebeurt het nooit weer."""
import re
PATROON = re.compile(r'''\b(?:claude|gemini|chatgpt|openai|subagent|agents?|helpers?|orchestrator|verwerker)\b
 |\b(?:scan|zoeklijst|zoeklog|index|inventarisnummer|kwartiernummer|naamgeno(?:ot|ten)|overgetypt|transcriptie)\b
 |\bniet\s+(?:gevonden|terug\s?gevonden|nagekeken|te\s+vinden)\b|\bnog\s+(?:niet\s+)?(?:gezocht|uitgezocht|uitzoeken|nagaan|nakijken)\b
 |\b(?:wij|we)\s+(?:\w+\s+){0,2}(?:vonden|zochten|weten|denken|kenden|gevonden|gezocht)\b|\b(?:vonden|zochten|weten|denken)\s+(?:wij|we)\b
 |\b(?:geen|deze|de)\s+akte\s+(?:noemt|zegt|bewijst)\b|\bpast\s+(?:bij|beter)\b|\bnamen\s+passen\b|\been\s+spoor\b|\btegenbewijs\b
 |\b(?:voor|tegen):|\bronde\s*\d|\bin\s+de\s+(?:app|stamboom|boom)\b|\bblijft\s+open\b|\b(?:TODO|XXX)\b|\b[pa]\d{4}\b''', re.I | re.X)


def treffers(tekst):
    for m in PATROON.finditer(tekst or ''):
        yield m[0], (tekst[max(0, m.start() - 35):m.end() + 35]).replace('\n', ' ')
