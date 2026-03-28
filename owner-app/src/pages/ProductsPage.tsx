import { useState, useCallback } from 'react';
import { Plus, Package } from 'lucide-react';
import { useProducts } from '../hooks/useApi';
import { updateProduct } from '../api/products';
import type { Product } from '../api/products';
import { formatAmount } from '../utils/formatters';
import { PAGE_SIZE } from '../utils/constants';
import TopBar from '../components/TopBar';
import SearchBar from '../components/SearchBar';
import ProductCard from '../components/ProductCard';
import EmptyState from '../components/EmptyState';

export default function ProductsPage() {
  const [search, setSearch] = useState('');
  const [lowStock, setLowStock] = useState(false);
  const [page, setPage] = useState(1);
  const [editing, setEditing] = useState<Product | null>(null);
  const [editPrice, setEditPrice] = useState('');
  const [editStock, setEditStock] = useState('');
  const [editThreshold, setEditThreshold] = useState('');

  const { data, isLoading, refetch } = useProducts({
    search: search || undefined,
    lowStock: lowStock || undefined,
    page,
    limit: PAGE_SIZE,
  });

  const handleSearch = useCallback((v: string) => { setSearch(v); setPage(1); }, []);

  function openEdit(p: Product) {
    setEditing(p);
    setEditPrice(String(p.salePrice / 100));
    setEditStock(String(p.stock));
    setEditThreshold(String(p.lowStockThreshold ?? ''));
  }

  async function saveEdit() {
    if (!editing) return;
    await updateProduct(editing.id, {
      salePrice: Number(editPrice) * 100,
      stock: Number(editStock),
      lowStockThreshold: editThreshold ? Number(editThreshold) : undefined,
    });
    setEditing(null);
    refetch();
  }

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title="Products" />
      <main className="px-4 py-4 space-y-3 max-w-2xl mx-auto">
        <SearchBar placeholder="Search products..." onChange={handleSearch} />

        <div className="flex gap-2">
          <button onClick={() => { setLowStock(false); setPage(1); }}
            className={`min-h-[44px] px-4 rounded-full text-sm font-medium ${!lowStock ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-700'}`}>
            All
          </button>
          <button onClick={() => { setLowStock(true); setPage(1); }}
            className={`min-h-[44px] px-4 rounded-full text-sm font-medium ${lowStock ? 'bg-red-600 text-white' : 'bg-gray-100 text-gray-700'}`}>
            Low Stock
          </button>
        </div>

        {isLoading ? (
          <div className="text-center py-12 text-gray-400">Loading...</div>
        ) : !data?.data.length ? (
          <EmptyState title="Koi product nahi" description="WhatsApp par product add karein" icon={Package} />
        ) : (
          <>
            <div className="space-y-2">
              {data.data.map((p) => (
                <ProductCard key={p.id} name={p.name} sellingPrice={p.salePrice}
                  unit={p.unit} currentStock={p.stock} lowStockThreshold={p.lowStockThreshold}
                  onClick={() => openEdit(p)} />
              ))}
            </div>
            {data.page < data.totalPages && (
              <button onClick={() => setPage((pg) => pg + 1)}
                className="w-full h-12 rounded-lg bg-gray-100 text-gray-700 font-medium text-sm">
                Aur dekhein
              </button>
            )}
          </>
        )}
      </main>

      {/* FAB */}
      <button className="fixed bottom-20 right-4 w-14 h-14 rounded-full bg-primary-600 text-white shadow-lg flex items-center justify-center z-30 md:bottom-6">
        <Plus size={28} />
      </button>

      {/* Edit Modal */}
      {editing && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-end sm:items-center justify-center p-4">
          <div className="bg-white w-full max-w-sm rounded-xl p-5 space-y-4">
            <h3 className="text-lg font-semibold">{editing.name}</h3>
            <label className="block text-sm text-gray-600">
              Price (Rs)
              <input type="number" value={editPrice} onChange={(e) => setEditPrice(e.target.value)}
                className="w-full h-12 rounded-lg bg-gray-100 px-4 text-lg mt-1" />
            </label>
            <label className="block text-sm text-gray-600">
              Stock ({editing.unit})
              <input type="number" value={editStock} onChange={(e) => setEditStock(e.target.value)}
                className="w-full h-12 rounded-lg bg-gray-100 px-4 text-lg mt-1" />
            </label>
            <label className="block text-sm text-gray-600">
              Low Stock Threshold
              <input type="number" value={editThreshold} onChange={(e) => setEditThreshold(e.target.value)}
                className="w-full h-12 rounded-lg bg-gray-100 px-4 text-lg mt-1" />
            </label>
            <div className="flex gap-3">
              <button onClick={() => setEditing(null)} className="flex-1 h-12 rounded-lg bg-gray-100 font-medium">Cancel</button>
              <button onClick={saveEdit} className="flex-1 h-12 rounded-lg bg-primary-600 text-white font-medium">Save</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
