from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models.usuarios import Usuario, Cargo

# Note: não colocamos '/api' aqui — o prefixo será definido no create_app()
usuario_bp = Blueprint('usuario_bp', __name__)

@usuario_bp.route('/criar_usuario', methods=['POST'])
def criar_usuario():
    try:
        data = request.get_json() or {}
        nome = (data.get('nome') or "").strip()
        email = (data.get('email') or "").strip().lower()
        senha = data.get('senha') or ""
        hierarquia = (data.get('hierarquia') or "").strip()

        if not nome or not email or not senha or not hierarquia:
            return jsonify({'success': False, 'message': 'Todos os campos são obrigatórios.'}), 400

        # Verifica duplicidade por email
        if Usuario.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Já existe usuário com esse email.'}), 400

        # Verifica duplicidade por nome + senha (compara hash)
        usuarios_mesmo_nome = Usuario.query.filter_by(nome=nome).all()
        for u in usuarios_mesmo_nome:
            if check_password_hash(u.senha, senha):
                return jsonify({'success': False, 'message': 'Já existe usuário com mesmo nome e senha.'}), 400

        # Busca cargo
        cargo = Cargo.query.filter_by(nome=hierarquia).first()
        if not cargo:
            return jsonify({'success': False, 'message': 'Cargo inválido.'}), 400

        # Salva novo usuário (hash da senha)
        hash_senha = generate_password_hash(senha)
        novo = Usuario(nome=nome, email=email, senha=hash_senha, cargo_id=cargo.id)
        db.session.add(novo)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Cadastro realizado com sucesso!'}), 201

    except Exception as e:
        # Em produção não exponha o erro, aqui mostramos para debug
        return jsonify({'success': False, 'message': f'Erro ao criar usuário: {str(e)}'}), 500
