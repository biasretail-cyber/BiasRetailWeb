import com.cloudbees.jenkins.plugins.sshcredentials.impl.BasicSSHUserPrivateKey
import com.cloudbees.plugins.credentials.CredentialsProvider
import com.cloudbees.plugins.credentials.CredentialsScope
import com.cloudbees.plugins.credentials.SystemCredentialsProvider
import com.cloudbees.plugins.credentials.domains.Domain
import jenkins.model.Jenkins

def credentialId = 'zaadcore-vps-ssh'
def username = System.getenv('JENKINS_VPS_SSH_USERNAME') ?: 'root'
def keyPath = '/run/jenkins-secrets/zaadcore_vps_ed25519'
def keyFile = new File(keyPath)

if (!keyFile.exists()) {
  println("Skipping ${credentialId}: private key file not found at ${keyPath}")
  return
}

def privateKey = keyFile.text
if (!privateKey.endsWith('\n')) {
  privateKey += '\n'
}

def jenkins = Jenkins.get()
def store = SystemCredentialsProvider.getInstance().getStore()
def domain = Domain.global()

def existing = CredentialsProvider.lookupCredentials(
  com.cloudbees.plugins.credentials.Credentials.class,
  jenkins,
  null,
  null,
).find { it.id == credentialId }

def replacement = new BasicSSHUserPrivateKey(
  CredentialsScope.GLOBAL,
  credentialId,
  username,
  new BasicSSHUserPrivateKey.DirectEntryPrivateKeySource(privateKey),
  '',
  'Zaadcore VPS deploy SSH key',
)

if (existing) {
  store.updateCredentials(domain, existing, replacement)
  println("Updated Jenkins credential ${credentialId} from ${keyPath}")
} else {
  store.addCredentials(domain, replacement)
  println("Created Jenkins credential ${credentialId} from ${keyPath}")
}