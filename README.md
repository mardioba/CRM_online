# CRM Online System

Um sistema de Customer Relationship Management (CRM) baseado na lógica de um laboratório de sistemas de gestão, construído com Python 3.x e Django 5.x.

## 🚀 Tecnologias Utilizadas
- **Backend:** Python 3.11+ e Django 5.0+
- **Frontend:** HTML, CSS, JavaScript e Bootstrap 5
- **Banco de Dados:** SQLite (default) / PostgreSQL (recomendado para produção)

## 📋 Pré-requisitos
- Python 3.11 ou superior
- Pip (gerenciador de pacotes do Python)
- Virtualenv (recomendado)

## 🔧 Guia de Instalação e Execução

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/seu-usuario/crm-online.git
   cd crm-online
   ```

2. **Crie e ative um ambiente virtual:**
   ```bash
   python -m venv venv
   # No Linux/macOS
   source venv/bin/activate
   # No Windows
   venv\Scripts\activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Realize as migrations do banco de dados:**
   ```bash
   python manage.py makemigrations core
   python manage.py migrate
   ```

5. **Crie um superusuário padrão (Admin):**
   ```bash
   python manage.py createsuperuser
   # Ou use o comando loaddata caso esteja configurado
   ```

6. **Inicie o servidor de desenvolvimento:**
   ```bash
   python manage.py runserver
   ```
   Acesse a aplicação em `http://127.0.0.1:8000/`.

## 👤 Usuário Admin Padrão sugerido para testes locais
- **Usuário:** `admin`
- **E-mail:** `admin@crm.local`
- **Senha:** `admin123`

## 📚 Documentação Técnica e Funcional

### Modelagem de Dados
- **User Customizado:** Extensão do `AbstractUser` do Django para suportar campos e vínculos adicionais.
- **Empresa (Company):** Representa a entidade corporativa com nome, CNPJ/NIF e data de criação.
- **Vínculo Empregatício (Employment):** Permite papéis variados (Proprietário, Administrador, Funcionário Comum) dentro de uma empresa, com aprovação pendente.
- **Cliente (Customer):** Entidade associada a uma empresa e a um vendedor responsável. Conta com registro de histórico quando o vendedor muda através de Django Signals.
- **Atividade (Activity):** Eventos como reuniões, ligações ou visitas, vinculadas a clientes.
- **Convites / Participantes:** Relação N:N para atividades, incluindo status (pendente, aceito, rejeitado) com disparo de notificação de e-mail (usando backend console).

### Lógica de Negócio de Permissões
- Somente **Proprietários** criam empresas e promovem funcionários para **Administradores**.
- Novos registros de funcionários recebem o status *Pendente* por padrão, precisando de aprovação de um Administrador ou Proprietário.
- Uso intenso de **Class-Based Views (CBVs)** e **Mixins** de permissão (`LoginRequiredMixin`, `UserPassesTestMixin`) para blindagem de acesso.
