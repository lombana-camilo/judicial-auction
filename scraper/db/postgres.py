from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sshtunnel import SSHTunnelForwarder
from config.envs import envs

# Config for database and SSH
user = envs['postgresql']['user']
password = envs['postgresql']['password']
remote_host = envs['postgresql']['host']
database_name = envs['postgresql']['name']

# SSH config
ssh_host = envs['postgresql']['ssh_host']
ssh_port = envs['postgresql']['ssh_port']
ssh_user = envs['postgresql']['ssh_user']
ssh_key_path = envs['postgresql']['ssh_key_path']

# Set up the SSH tunnel
server = SSHTunnelForwarder(
    (ssh_host, ssh_port),
    ssh_username=ssh_user,
    ssh_private_key=ssh_key_path,
    remote_bind_address=(remote_host, 5432),  # PostgreSQL's default port on the remote server
    local_bind_address=('localhost', 5432)    # Local port forwarding to 5432
)

server.start()  # Start the SSH tunnel

# Create a local database URL to connect through the SSH tunnel
DATABASE_URL = f"postgresql://{user}:{password}@localhost:{server.local_bind_port}/{database_name}"

# Set up SQLAlchemy engine and session
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# To close the SSH tunnel after you're done
def close_ssh_tunnel():
    server.stop()
