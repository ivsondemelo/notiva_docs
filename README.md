# notiva_docs

O Notiva é Docs uma plataforma web que permite a profissionais autônomos e pequenas empresas criarem documentos comerciais personalizados em poucos minutos.

O usuário informa os dados, escolhe um modelo, personaliza sua identidade visual e gera um documento profissional em PDF.

Quero que ele seja uma ferramenta que ajude pequenos negócios a profissionalizar sua comunicação comercial.

Quando um cliente solicita um orçamento, ele precisa:
1. Organizar as informações do cliente.
2. Descrever o serviço.
3. Calcular materiais e mão de obra.
4. Montar o orçamento.
5. Criar um documento apresentável.
6. Enviar o arquivo ao cliente.

O Notiva Docs simplificaria tudo isso.


ANTES DE TUDO! **IMPORTANTE!**
Instale as dependências digitando pip install -r requirements.txt. no terminal da sua IDE.

Rode a aplicação através do "run.py" e cole o IP: http://127.0.0.1:5000 no seu navegador.


ROADMAP DE TESTES! (Marcar os testes válidos e os inválidos deixar desmarcados)

1. Cadastro e autenticação

Cadastro de empresa
- [ ] Cadastrar uma empresa com todos os dados.
- [ ] Cadastrar uma empresa sem documento.
- [ ] Tentar cadastrar sem nome.
- [ ] Tentar cadastrar com campos obrigatórios vazios.
- [ ] Tentar cadastrar documento duplicado, quando aplicável.

Cadastro de usuário
- [ ] Verificar se o primeiro usuário recebe papel de administrador.
- [ ] Tentar cadastrar e-mail já existente.
- [ ] Tentar cadastrar senha inferior a 8 caracteres.
- [ ] Verificar se o usuário entra automaticamente após o cadastro.

Login e logout
- [ ] Entrar com credenciais corretas.
- [ ] Tentar entrar com senha incorreta.
- [ ] Tentar entrar com e-mail inexistente.
- [ ] Sair da conta.
- [ ] Tentar acessar páginas protegidas sem login.


2. Gerenciamento da empresa

- [ ] Visualizar os dados da empresa.
- [ ] Editar nome.
- [ ] Editar documento.
- [ ] Editar telefone e e-mail.
- [ ] Editar endereço.
- [ ] Salvar alterações.
- [ ] Atualizar a página e verificar se os dados continuam salvos.


3. Gerenciamento de clientes

- [ ] Cadastrar cliente.
- [ ] Cadastrar vários clientes.
- [ ] Editar cliente.
- [ ] Excluir cliente.
- [ ] Pesquisar clientes, se disponível.
- [ ] Tentar cadastrar dados obrigatórios vazios.
- [ ] Verificar se os clientes permanecem associados à empresa correta.


4. Gerenciamento de usuários

- [ ] Cadastrar funcionário.
- [ ] Editar dados de usuário.
- [ ] Alterar papel. (Funcionário para Adminstrador)
- [ ] Desativar usuário
- [ ] Verificar se usuário desativado não consegue entrar.
- [ ] Verificar se um funcionário não consegue executar operações exclusivas do administrador.


5. Cadastro e gerenciamento de orçamentos

- [ ] Criar orçamento com um item.
- [ ] Criar orçamento com vários itens.
- [ ] Adicionar e remover itens antes de salvar.
- [ ] Criar orçamento com desconto por item.
- [ ] Criar orçamento com desconto geral.
- [ ] Criar orçamento sem desconto.
- [ ] Definir validade.
- [ ] Criar orçamento sem validade, caso permitido.
- [ ] Tentar criar orçamento sem cliente.
- [ ] Tentar criar orçamento sem título.
- [ ] Tentar inserir quantidade zero.
- [ ] Tentar inserir preço negativo.
- [ ] Tentar inserir desconto superior ao valor do item.


7. Listagem, edição e consulta de orçamentos

- [ ] Visualizar todos os orçamentos.
- [ ] Pesquisar pelo número.
- [ ] Pesquisar pelo nome do cliente.
- [ ] Filtrar por rascunho.
- [ ] Filtrar por enviado.
- [ ] Filtrar por aprovado.
- [ ] Filtrar por recusado.
- [ ] Filtrar por cancelado.
- [ ] Abrir detalhes de um orçamento.
- [ ] Editar orçamento em rascunho.
- [ ] Tentar editar orçamento que não esteja em rascunho.
- [ ] Verificar se os itens e valores permanecem corretos após edição.


8. Status, exclusão e cancelamento

- [ ] Alterar status para enviado.
- [ ] Alterar status para aprovado.
- [ ] Alterar status para recusado.
- [ ] Cancelar um orçamento.
- [ ] Tentar cancelar novamente um orçamento cancelado.
- [ ] Verificar se o orçamento cancelado continua disponível.
- [ ] Verificar se os itens e valores continuam preservados.
- [ ] Excluir um orçamento em rascunho.
- [ ] Tentar excluir orçamento enviado.
- [ ] Tentar excluir orçamento aprovado.
- [ ] Confirmar que a exclusão remove o registro e seus itens.


DESDE JÁ AGRADEÇO A AJUDA, VOCÊ ESTÁ CONTRIBUINDO MUITO COM OS MEUS ESTUDOS!

(Favor me enviar este README preenchido no WhatsApp.)