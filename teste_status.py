from app.validacoes import status_orcamento_permitido

assert status_orcamento_permitido("rascunho", "enviado")
assert status_orcamento_permitido("enviado", "aprovado")
assert status_orcamento_permitido("enviado", "recusado")
assert status_orcamento_permitido("aprovado", "cancelado")

assert not status_orcamento_permitido("cancelado", "aprovado")
assert not status_orcamento_permitido("aprovado", "rascunho")
assert not status_orcamento_permitido("recusado", "enviado")

print("Todos os testes de transição passaram!")