<?php

declare(strict_types=1);

namespace DoctrineMigrations;

use Doctrine\DBAL\Schema\Schema;
use Doctrine\Migrations\AbstractMigration;

final class Version20260905150000 extends AbstractMigration
{
    public function getDescription(): string
    {
        return 'Ajoute pdfUrl sur les produits (fiche PDF hébergée en externe).';
    }

    public function up(Schema $schema): void
    {
        $this->addSql('ALTER TABLE upa_module_catalog_product ADD pdfUrl VARCHAR(255) DEFAULT NULL');
    }

    public function down(Schema $schema): void
    {
        $this->addSql('ALTER TABLE upa_module_catalog_product DROP pdfUrl');
    }
}
